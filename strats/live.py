"""Live track record of B: tomorrow's positions before the 12:00 auction, settled once the
ID-AEP is out.

signal: takes the engine's signal as de-power-spread published it and sets its shorts to zero.
        If it is not published yet, waits for a later slot; only from 11:35 local runs the
        engine itself (with the engine's published month model, if any) and marks the day as
        an own run. Same window as the engine (engine_live.window); a file finished after 11:50
        is marked late and never counted. The push of signals/YYYY-MM-DD.* and the
        Actions run log are the timestamped public record.
settle: books every counted signal whose ID-AEP is known, with the engine's PnL function,
        together with its legs (A, A's shorts, always long, capped spread), into
        live/ledger.csv and the README.
"""
from __future__ import annotations

import io
import json
import logging
import os
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from . import ENGINE, analysis, config, rule
from .report import _fmt
from dps import config as dconf
from dps import live as engine_live
from dps import store
from dps.report import update_section
from dps.util import BERLIN, gate_closure, issue_time, now, qh_index, spread_known_at

LOG = logging.getLogger(__name__)
CAP = config.CAPS[0]
COLUMNS = ["day", "late", "generated_at", "qh_long", "mwh_b", "net_b", "net_a", "net_a_short", "net_always_long",
           f"net_b_cap{int(CAP)}", f"net_a_cap{int(CAP)}", "missing_exit_qh", "engine_source"]


def _paths(day: date, root: str | None = None) -> tuple[Path, Path]:
    base = Path(root or config.SIGNALS_DIR) / f"{day:%Y-%m-%d}"
    return base.with_suffix(".csv"), base.with_suffix(".json")


def _tomorrow(t: pd.Timestamp) -> date:
    return t.tz_convert(BERLIN).date() + timedelta(days=1)


def status(day: date | None = None, t: pd.Timestamp | None = None) -> dict:
    """Is a signal due now? exists / too early / too late / due (cheap, no data needed)."""
    t = now() if t is None else t
    day = day or _tomorrow(t)
    opens, closes = engine_live.window(day)
    if _paths(day)[1].exists():
        s = "exists"
    elif t < opens:
        s = "too early"
    elif t > closes:
        s = "too late"
    else:
        s = "due"
    return {"status": s, "day": str(day), "opens": opens.isoformat(), "closes": closes.isoformat()}


def _engine_file(path: str) -> bytes | None:
    """A file of the engine repository's main branch, None if it does not exist (yet)."""
    headers = {"Accept": "application/vnd.github.raw", "X-GitHub-Api-Version": "2022-11-28"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    url = f"https://api.github.com/repos/{config.ENGINE_REPO}/contents/{path}"
    for attempt in range(3):
        try:
            r = requests.get(url, headers=headers, params={"ref": "main"}, timeout=30)
        except requests.RequestException as exc:
            LOG.warning("engine file %s: %s", path, type(exc).__name__)
            continue
        if r.status_code == 404:
            return None
        if r.ok:
            return r.content
        LOG.warning("engine file %s: HTTP %s", path, r.status_code)
    return None


def published_signal(day: date) -> tuple[pd.DataFrame, dict] | None:
    """The engine's signal for `day` as de-power-spread committed it, if complete and consistent."""
    js = _engine_file(f"signals/{day:%Y-%m-%d}.json")
    csv = _engine_file(f"signals/{day:%Y-%m-%d}.csv") if js else None
    if js is None or csv is None:
        return None
    meta = json.loads(js)
    a = pd.read_csv(io.BytesIO(csv))
    ok = (meta.get("delivery_day") == str(day) and len(a) == len(qh_index(day))
          and set(a["side"].unique()) <= {-1, 0, 1})
    if not ok:
        LOG.warning("published engine signal for %s is inconsistent, ignored", day)
        return None
    return a, meta


def fetch_month_model(day: date) -> bool:
    """Copy the engine's published model of `day`'s month into the engine's scratch live
    folder, so an own run uses the same frozen model. Best effort."""
    pkl, js = engine_live.model_paths(day)
    files = {p: _engine_file(f"live/models/{p.name}") for p in (pkl, js)}
    if any(v is None for v in files.values()):
        return False
    pkl.parent.mkdir(parents=True, exist_ok=True)
    for p, data in files.items():
        p.write_bytes(data)
    return True


def signal(day: date | None = None, force: bool = False) -> dict:
    t = now()
    day = day or _tomorrow(t)
    st = status(day, t)
    if st["status"] != "due" and not force:
        return st
    pub = published_signal(day)
    if pub is not None:
        a, ameta = pub
        source = "published"
    else:
        fallback_from = issue_time(day) + pd.Timedelta(minutes=config.ENGINE_FALLBACK_MIN_AFTER_ISSUE)
        if t < fallback_from and not force:
            return {"status": "waiting for the engine's published signal", "day": str(day),
                    "own_run_from": fallback_from.isoformat()}
        model = fetch_month_model(day)
        eng = engine_live.signal(day, force=force)
        a_csv, a_json = _paths(day, dconf.SIGNALS_DIR)
        if eng.get("status") not in ("written", "exists") or not a_json.exists():
            st = str(eng.get("status"))
            if st.startswith("not traded: "):           # the engine's data check: keep the reason in the record
                engine_live.record_blocked(day, st.removeprefix("not traded: "), t, live_dir=config.LIVE_DIR)
            return {"status": f"engine: {st}", "day": str(day)}
        a = pd.read_csv(a_csv)
        ameta = json.loads(a_json.read_text())
        source = "own_run"
        LOG.warning("no published engine signal for %s: own engine run (%s month model)", day,
                    "published" if model else "own")
    side_a = a["side"].to_numpy(dtype="float64")
    side_b = rule.long_only(side_a)
    out = pd.DataFrame({"ts_utc": a["ts_utc"], "local": a["local"], "side": side_b.astype(int),
                        "size_mw": np.where(side_b != 0, ameta["size_mw"], 0.0), "side_engine": side_a.astype(int),
                        "pred_spread_eur_mwh": a["pred_spread_eur_mwh"]})
    csv_path, meta_path = _paths(day)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(csv_path, index=False)
    written = now()                                  # lateness is judged when the file exists
    meta = {
        "strategy": config.NAME, "rule": "engine positions, every short set to zero",
        "delivery_day": str(day), "started_at": t.isoformat(), "generated_at": written.isoformat(),
        "gate_closure": gate_closure(day).isoformat(), "late": bool(written > engine_live.window(day)[1]),
        "quarter_hours": int(len(out)), "long": int((side_b > 0).sum()), "size_mw": ameta["size_mw"],
        "engine_long": int((side_a > 0).sum()), "engine_short": int((side_a < 0).sum()),
        "engine_source": source,
        "engine_commit": analysis._git(ENGINE) if source == "own_run" else None,
        "engine": {k: ameta.get(k) for k in ("generated_at", "as_of", "threshold_eur_mwh", "train_days", "features",
                                             "weather_age_h", "weather_gaps", "spread_last_known_day", "hf_revisions",
                                             "model")},
    }
    meta_path.write_text(json.dumps(meta, indent=1))
    LOG.info("signal %s: %d long (engine %d long, %d short)%s", day, meta["long"], meta["engine_long"],
             meta["engine_short"], " (LATE, not counted)" if meta["late"] else "")
    return {"status": "written", **meta}


def _counted(meta: dict) -> bool:
    if meta.get("late", False):
        return False
    try:
        return pd.Timestamp(meta["generated_at"]) < pd.Timestamp(meta["gate_closure"])
    except (KeyError, ValueError):
        return False


def kill_line(counted: pd.DataFrame) -> float | None:
    """KILL_QUANTILE of the backtest's summed PnL over windows as long as the live record."""
    p = Path(config.REPORTS_DIR) / "daily.csv"
    n = len(counted)
    if not p.is_file() or n == 0:
        return None
    b = pd.read_csv(p)["B"].astype("float64")
    if n > len(b):
        return None
    return float(b.rolling(n).sum().dropna().quantile(config.KILL_QUANTILE))


def evaluation(counted: pd.DataFrame) -> dict | None:
    """The pre-registered decision, once EVAL_LIVE_DAYS counted days exist."""
    if len(counted) < config.EVAL_LIVE_DAYS:
        return None
    c = counted.head(config.EVAL_LIVE_DAYS)
    raw = analysis.paired(c["net_b"].reset_index(drop=True), c["net_a"].reset_index(drop=True))
    cap = analysis.paired(c[f"net_b_cap{int(CAP)}"].reset_index(drop=True), c[f"net_a_cap{int(CAP)}"].reset_index(drop=True))
    dd_b = float((c["net_b"].cumsum() - c["net_b"].cumsum().cummax().clip(lower=0)).min())
    dd_a = float((c["net_a"].cumsum() - c["net_a"].cumsum().cummax().clip(lower=0)).min())
    ok = bool((raw["t_equal_risk"] or -9) > config.EVAL_T and (cap["t_equal_risk"] or -9) > config.EVAL_T and dd_b >= dd_a)
    return {"t_equal_risk": raw["t_equal_risk"], "t_equal_risk_capped": cap["t_equal_risk"], "maxdd_b": dd_b, "maxdd_a": dd_a,
            "b_replaces_a": ok}


def settle() -> dict:
    """Recompute the ledger from all signal files whose ID-AEP is known."""
    t = now()
    da = store.read("da").set_index("ts")["da"].astype("float64")
    ida = store.read("id_aep").set_index("ts")["id_aep"].astype("float64")
    rows, pending, signal_days = [], [], []
    for meta_path in sorted(Path(config.SIGNALS_DIR).glob("*.json")):
        meta = json.loads(meta_path.read_text())
        day = date.fromisoformat(meta["delivery_day"])
        signal_days.append(day)
        sig = pd.read_csv(meta_path.with_suffix(".csv"))
        idx = pd.DatetimeIndex(pd.to_datetime(sig["ts_utc"], utc=True))
        m = pd.DataFrame({"day": str(day), "da": da.reindex(idx).to_numpy(), "id_aep": ida.reindex(idx).to_numpy()})
        complete = m["id_aep"].notna().sum() >= 0.9 * len(qh_index(day))
        if m["da"].isna().all() or not (complete or t >= spread_known_at(day) + pd.Timedelta(days=1)):
            pending.append(str(day))
            continue
        legs = rule.legs(sig["side_engine"].to_numpy())
        assert np.array_equal(legs["B"], sig["side"].to_numpy(dtype="float64")), f"{day}: B is not the engine without shorts"
        r = {k: analysis.leg_pnl(s, m) for k, s in legs.items()}
        rows.append({"day": str(day), "late": not _counted(meta), "generated_at": meta["generated_at"],
                     "qh_long": int((legs["B"] > 0).sum()), "mwh_b": float(r["B"]["mwh"].sum()),
                     "net_b": round(float(r["B"]["net"].sum()), 2), "net_a": round(float(r["A"]["net"].sum()), 2),
                     "net_a_short": round(float(r["A_short"]["net"].sum()), 2),
                     "net_always_long": round(float(r["always_long"]["net"].sum()), 2),
                     f"net_b_cap{int(CAP)}": round(float(analysis.leg_pnl(legs["B"], m, CAP)["net"].sum()), 2),
                     f"net_a_cap{int(CAP)}": round(float(analysis.leg_pnl(legs["A"], m, CAP)["net"].sum()), 2),
                     "missing_exit_qh": int(r["B"]["missing_exit"].sum()),
                     "engine_source": meta.get("engine_source", "")})
    ledger = pd.DataFrame(rows, columns=COLUMNS)
    live = Path(config.LIVE_DIR)
    live.mkdir(parents=True, exist_ok=True)
    ledger.to_csv(live / "ledger.csv", index=False)
    missing = engine_live.missing_days(signal_days, t)
    body = live_markdown(ledger, pending, missing, engine_live.blocked_reasons(config.LIVE_DIR))
    (live / "SUMMARY.md").write_text("# Live track record: B (long-only)\n\n" + body)
    update_section(Path(config.README), "LIVE", body)
    counted = ledger[~ledger["late"].astype(bool)] if not ledger.empty else ledger
    return {"settled_days": int(len(counted)), "pending": pending, "missing": missing,
            "net_b": round(float(counted["net_b"].sum()), 2) if len(counted) else 0.0,
            "net_a": round(float(counted["net_a"].sum()), 2) if len(counted) else 0.0}


def _days(n: int) -> str:
    return f"{n} day" if n == 1 else f"{n} days"


def live_markdown(ledger: pd.DataFrame, pending: list[str], missing: list[str] = (),
                  blocked: dict[str, str] | None = None) -> str:
    f = _fmt
    counted = ledger[~ledger["late"].astype(bool)] if not ledger.empty else ledger
    late = ledger[ledger["late"].astype(bool)] if not ledger.empty else ledger
    notes = []
    if len(late):
        notes.append(f"Finished after 11:50 and therefore not counted: {', '.join(late['day'])}")
    own = ledger[ledger["engine_source"] == "own_run"] if "engine_source" in ledger and not ledger.empty else ledger.iloc[0:0]
    if len(own):
        notes.append("Engine signal computed here because de-power-spread had not published one by 11:35 "
                     f"(A can differ from the engine's record): {', '.join(own['day'])}")
    if missing:
        notes.append(engine_live.no_signal_note(list(missing), blocked or {}))
    if pending:
        notes.append(f"Waiting for ID-AEP: {', '.join(pending)}")
    tail = "".join(f"\n\n{n}" for n in notes)
    if counted.empty:
        return ("_No settled day yet. Signals are in `signals/`; they are settled once the ID-AEP is "
                "published._" + tail + "\n")
    n = len(counted)
    b, a = counted["net_b"], counted["net_a"]
    mwh = float(counted["mwh_b"].sum())
    per = f" ({f(b.sum() / mwh, 2, True)} €/MWh)" if mwh else ""
    cap = f"net_b_cap{int(CAP)}"
    bd = b.set_axis(counted["day"])
    best = (f" B without its best day ({bd.idxmax()}, {f(bd.max(), 0, True)} €): {f(bd.sum() - bd.max(), 0, True)} €."
            if n > 1 else "")
    lines = [
        f"{_days(n)} settled ({counted['day'].min()} to {counted['day'].max()}).{best}", "",
        "| | B: long-only | A: engine (reference) | A's shorts | Always long |", "|---|---:|---:|---:|---:|",
        f"| Net € | **{f(b.sum(), 0, True)}**{per} | {f(a.sum(), 0, True)} | {f(counted['net_a_short'].sum(), 0, True)} | "
        f"{f(counted['net_always_long'].sum(), 0, True)} |",
        f"| Spread capped ±{int(CAP)} €/MWh | {f(counted[cap].sum(), 0, True)} | "
        f"{f(counted[f'net_a_cap{int(CAP)}'].sum(), 0, True)} | | |",
        f"| Days in profit | {int((b > 0).sum())} of {n} | {int((a > 0).sum())} of {n} | | |", "",
    ]
    kl = kill_line(counted)
    if kl is not None:
        state = "breached: B is shut down" if b.sum() < kl else "not reached"
        lines.append(f"Stop line after {_days(n)} ({f(100 * config.KILL_QUANTILE, 0)} % quantile of the backtest over "
                     f"periods of the same length): {f(kl, 0, True)} €, {state}.")
    ev = evaluation(counted)
    if ev is None:
        lines.append(f"Pre-registered evaluation after {config.EVAL_LIVE_DAYS} counted days: {n} of "
                     f"{config.EVAL_LIVE_DAYS}.")
    else:
        verdict = "B replaces A" if ev["b_replaces_a"] else "A stays"
        lines.append(f"Evaluation after {config.EVAL_LIVE_DAYS} days: t at equal risk {f(ev['t_equal_risk'], 2)}, "
                     f"capped {f(ev['t_equal_risk_capped'], 2)}; max drawdown B {f(ev['maxdd_b'], 0, True)} €, "
                     f"A {f(ev['maxdd_a'], 0, True)} €. **{verdict}.**")
    lines += ["", "| Delivery day | Signal ready (UTC) | Long quarter hours | B € | A € | Always long € | B cumulative € |",
              "|---|---|---:|---:|---:|---:|---:|"]
    cum = b.cumsum()
    for i, r in counted.tail(14).iterrows():
        gen = pd.Timestamp(r["generated_at"]).tz_convert("UTC").strftime("%Y-%m-%d %H:%M")
        lines.append(f"| {r['day']} | {gen} | {r['qh_long']} | {f(r['net_b'], 0, True)} | {f(r['net_a'], 0, True)} | "
                     f"{f(r['net_always_long'], 0, True)} | {f(cum[i], 0, True)} |")
    return "\n".join(lines) + tail + "\n"
