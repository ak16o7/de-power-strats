"""reports/REPORT.md, reports/pnl.png and the generated sections of the README."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from . import config
from dps.report import update_section


def _fmt(x, nd=0, signed=False):
    """Numbers in English format. Own copy: the engine is a pinned submodule."""
    if x is None or (isinstance(x, float) and pd.isna(x)):
        return "–"
    return f"{x:+,.{nd}f}" if signed else f"{x:,.{nd}f}"


INK, INK2, GRID, SURFACE = "#0b0b0b", "#8a8984", "#e4e3df", "#fcfcfb"
BLUE = "#2a78d6"
NAMES = {"B": "B: long-only", "A": "A: engine (long/short)", "always_long": "always long"}


LIVE_COLS = {"net_b": "B", "net_a": "A", "net_always_long": "always_long"}


def live_daily(ledger_path: Path | None = None) -> pd.DataFrame:
    """Counted live days (late signals never count): B, A and always long per delivery day."""
    p = ledger_path or Path(config.LIVE_DIR) / "ledger.csv"
    if not p.is_file():
        return pd.DataFrame(columns=list(LIVE_COLS.values()), dtype="float64")
    lg = pd.read_csv(p, dtype={"day": str})
    lg = lg[~lg["late"].astype(bool)]
    return lg.groupby(pd.to_datetime(lg["day"]))[list(LIVE_COLS)].sum().rename(columns=LIVE_COLS).astype("float64")


def chart(daily: pd.DataFrame, an: dict, out: Path, live: pd.DataFrame | None = None,
          live_start: str | None = None) -> None:
    """Cumulative PnL of B, A and always long. Each line is the backtest up to the day before
    `live_start` and the live record from then on (B and A from the actual signals, always long
    on the same days' prices); a dashed line marks the switch."""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 7.2), gridspec_kw={"height_ratios": [3, 2]}, facecolor=SURFACE)
    d = daily[list(NAMES)].copy()
    d.index = pd.to_datetime(d.index)
    switch = pd.Timestamp(live_start) if live_start and live is not None and len(live) else None
    if switch is not None:
        d = pd.concat([d[d.index < switch], live[live.index >= switch][list(NAMES)]])
    d = d.reindex(pd.date_range(d.index.min(), d.index.max(), freq="D"), fill_value=0.0)
    for k, color, ls, lw in (("always_long", INK2, "--", 1.2), ("A", INK, "-", 1.4), ("B", BLUE, "-", 2.0)):
        cum = d[k].cumsum() / 1e3
        ax1.plot(cum.index, cum.to_numpy(), color=color, ls=ls, lw=lw, label=NAMES[k])
    title = "Backtest: 10 MW per quarter hour, exit ID-AEP, after costs"
    if switch is not None:
        cum = d["B"].cumsum() / 1e3
        before = cum[cum.index < switch]
        bt_end = float(before.iloc[-1]) if len(before) else 0.0
        ax1.axvline(switch, color=INK2, lw=0.9, ls="--")
        ax1.annotate(f"Backtest: B {_fmt(bt_end, 1, True)} k€", (switch, 1), xycoords=("data", "axes fraction"),
                     xytext=(-5, -2), textcoords="offset points", ha="right", va="top", fontsize=8, color=INK)
        ax1.annotate(f"Live from {switch:%-d %b %Y}: B {_fmt(float(cum.iloc[-1]) - bt_end, 1, True)} k€", (switch, 1),
                     xycoords=("data", "axes fraction"), xytext=(5, -2), textcoords="offset points", ha="left",
                     va="top", fontsize=8, color=INK)
        title = "Backtest, then live: 10 MW per quarter hour, exit ID-AEP, after costs"
    ax1.axhline(0, color=GRID, lw=1)
    ax1.set_ylabel("cumulative net PnL, k€")
    ax1.set_title(title, loc="left", fontsize=11, color=INK)
    ax1.legend(frameon=False, loc="upper left", bbox_to_anchor=(0, 0.93))
    if an.get("by_hour"):
        h = pd.DataFrame(an["by_hour"]).T.sort_index()
        h.index = h.index.astype(int)
        ax2.bar(h.index - 0.2, h["mean"], width=0.4, color=BLUE, label="mean")
        ax2.bar(h.index + 0.2, h["median"], width=0.4, color=INK2, label="median")
        ax2.axhline(0, color=INK, lw=0.8)
        ax2.set_xticks(range(0, 24, 2))
        ax2.set_xlabel("hour (delivery, local)")
        ax2.set_ylabel("ID-AEP − DA, €/MWh")
        ax2.set_title("Spread per hour: the mean comes from a few spikes", loc="left", fontsize=11, color=INK)
        ax2.legend(frameon=False, loc="upper left", ncol=2)
    for ax in (ax1, ax2):
        ax.set_facecolor(SURFACE)
        ax.grid(axis="y", color=GRID, lw=0.8)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(out, dpi=140, facecolor=SURFACE)
    plt.close(fig)


def _row(label, vals):
    return f"| {label} | " + " | ".join(vals) + " |"


def key_table(bt: dict) -> list[str]:
    L, c = bt["legs"], bt["capped"]
    ks = ("B", "A", "always_long")
    cap = [str(int(x)) for x in config.CAPS]
    rows = [
        "| | **B: long-only** | A: engine | always long |", "|---|---:|---:|---:|",
        _row("Net PnL €", [_fmt(L[k]["net_eur"], 0, True) for k in ks]),
        _row("Volume MWh", [_fmt(L[k]["mwh"]) for k in ks]),
        _row("€/MWh", [_fmt(L[k]["eur_per_mwh"], 2, True) for k in ks]),
        _row("Sharpe p.a. (daily)", [_fmt(L[k]["sharpe_daily_ann"], 2) for k in ks]),
        _row("t (HAC, daily)", [_fmt(L[k]["t_daily_hac"], 2) for k in ks]),
        _row("Max drawdown €", [_fmt(L[k]["max_drawdown_eur"], 0, True) for k in ks]),
        _row("Worst day €", [_fmt(L[k]["worst_day_eur"], 0, True) for k in ks]),
        _row("Break-even slippage €/MWh", [_fmt(L[k]["break_even_slippage_eur_mwh"], 1) for k in ks]),
    ]
    for cp in cap:
        rows.append(_row(f"Spread capped ±{cp} €/MWh: PnL € (t)",
                         [f"{_fmt(c[k][cp]['net_eur'], 0, True)} ({_fmt(c[k][cp]['t_daily_hac'], 2)})" for k in ks]))
    rows += [
        _row(f"Without the {config.BEST_DAYS} best days €", [_fmt(L[k]["without_best_days_eur"], 0, True) for k in ks]),
        _row(f"The {config.TOP_QH} best quarter hours €", [_fmt(L[k]["top_qh_net_eur"], 0, True) for k in ks]),
        _row("Sharpe 1st / 2nd half", [f"{_fmt(L[k]['sharpe_first_half'], 2)} / {_fmt(L[k]['sharpe_second_half'], 2)}" for k in ks]),
        _row("Months in profit", [f"{L[k]['positive_months']} of {L[k]['months']}" for k in ks]),
    ]
    return rows


def comparison_lines(bt: dict) -> list[str]:
    P, L = bt["paired"], bt["legs"]
    c = str(int(config.CAPS[0]))
    pa, pl, pc = P["B_vs_A"], P["B_vs_always_long"], P[f"B_vs_A_capped_{c}"]
    sh = L["A_short"]
    ci = lambda p: f"[{_fmt(p['sharpe_diff_ci90'][0], 2)}, {_fmt(p['sharpe_diff_ci90'][1], 2)}]" if p.get("sharpe_diff_ci90") else "–"
    return [
        f"- **Decomposition:** A = B + A's shorts. The shorts alone: {_fmt(sh['net_eur'], 0, True)} € on "
        f"{_fmt(sh['mwh'])} MWh (t {_fmt(sh['t_daily_hac'], 2)}).",
        f"- **B vs. A:** {_fmt(pa['mean_diff_eur_per_day'], 0, True)} €/day; at equal risk t = "
        f"{_fmt(pa['t_equal_risk'], 2)}; Sharpe difference {_fmt(pa['sharpe_diff'], 2, True)}, block bootstrap "
        f"P(Sharpe B > A) = {_fmt(pa['p_sharpe_higher'], 2)}, 90 % interval {ci(pa)}.",
        f"- **B vs. A, spread capped ±{c} €/MWh:** at equal risk t = {_fmt(pc['t_equal_risk'], 2)}, "
        f"P(Sharpe B > A) = {_fmt(pc['p_sharpe_higher'], 2)}.",
        f"- **B vs. always long:** at equal risk t = {_fmt(pl['t_equal_risk'], 2)}; "
        f"P(Sharpe B > always long) = {_fmt(pl['p_sharpe_higher'], 2)}, 90 % interval {ci(pl)}.",
    ]


def reading(bt: dict) -> list[str]:
    """Generated reading of the numbers, so the prose cannot go stale."""
    L, c = bt["legs"], bt["capped"]
    cp = str(int(config.CAPS[0]))
    out = []
    b_un, a_un = L["B"]["sharpe_daily_ann"] or 0, L["A"]["sharpe_daily_ann"] or 0
    b_c, a_c = c["B"][cp]["sharpe_daily_ann"] or 0, c["A"][cp]["sharpe_daily_ann"] or 0
    if b_un > a_un and b_c < a_c:
        out.append(f"- Uncapped, B has the higher Sharpe ({_fmt(b_un, 2)} vs. {_fmt(a_un, 2)}); with the spread "
                   f"capped, A does ({_fmt(a_c, 2)} vs. {_fmt(b_c, 2)}). So B wins on the spike tail, A on the normal "
                   "quarter hours. Which view counts depends on whether the ID-AEP spike prices can actually be "
                   "captured.")
    elif b_un > a_un and b_c >= a_c:
        out.append(f"- B has the higher Sharpe both uncapped ({_fmt(b_un, 2)} vs. {_fmt(a_un, 2)}) and with the "
                   f"spread capped ({_fmt(b_c, 2)} vs. {_fmt(a_c, 2)}).")
    else:
        out.append(f"- Uncapped, B has no higher Sharpe than A ({_fmt(b_un, 2)} vs. {_fmt(a_un, 2)}).")
    tot, wo = L["B"]["net_eur"], L["B"]["without_best_days_eur"]
    if tot and tot > 0:
        share = (f"B is at {_fmt(wo, 0, True)} €: the whole profit comes from those days" if wo <= 0 else
                 f"B keeps {_fmt(wo, 0, True)} € ({_fmt(100 * wo / tot, 0)} % of the profit)")
        out.append(f"- Concentration: without its {config.BEST_DAYS} best days {share}. The profile is right-skewed: "
                   "many small losing days, a few big winning days.")
    al = L["always_long"]
    out.append(f"- The unconditional long premium (always long: Sharpe {_fmt(al['sharpe_daily_ann'], 2)}, capped ±{cp}: "
               f"{_fmt(c['always_long'][cp]['net_eur'], 0, True)} €) is almost entirely spike premium. B filters it with "
               f"the engine's forecasts: capped at ±{cp}, B keeps {_fmt(c['B'][cp]['net_eur'], 0, True)} €.")
    return out


def anatomy_markdown(an: dict) -> str:
    if not an:
        return "_No data._\n"
    return "\n".join([
        f"All {_fmt(an['quarter_hours'])} quarter hours from {an['from']} to {an['to']}:", "",
        "| ID-AEP − DA | €/MWh |", "|---|---:|",
        f"| Mean | {_fmt(an['mean'], 2, True)} |",
        f"| **Median** | **{_fmt(an['median'], 2, True)}** |",
        f"| Mean without the outer 5 % on each side | {_fmt(an['trimmed_mean_5'], 2, True)} |",
        f"| Mean of quarter hours with \\|spread\\| ≤ 100 €/MWh | {_fmt(an['body_mean_abs_le_100'], 2, True)} |",
        f"| Share of quarter hours with ID-AEP > DA | {_fmt(100 * an['share_positive'], 0)} % |",
        f"| Share of the top 1 % in the sum of all spreads | **{_fmt(100 * an['top1pct_share_of_sum'], 0)} %** |",
        "",
        f"Spikes above +{_fmt(config.SPIKE_EUR_MWH)} €/MWh: {an['spikes_up']} quarter hours on {an['spike_days']} days; "
        f"below −{_fmt(config.SPIKE_EUR_MWH)} €/MWh: {an['spikes_down']}. They cluster in the ramp hours "
        "(chart below).", ""])


def _rob_label(key: str, v: dict) -> str:
    """Labels live in the code, numbers in the JSON (the stored labels are German)."""
    if key.startswith("threshold_"):
        return f"fixed threshold {key.split('_', 1)[1]} €/MWh"
    if key.startswith("seeds_"):
        return f"{key.split('_', 1)[1]}, seeds {config.ROBUST_SEEDS[0]}–{config.ROBUST_SEEDS[-1]}"
    return v.get("label", key)


def readme_results(bt: dict, image: str = "reports/pnl.png", live_start: str | None = None) -> str:
    tp = bt["test_period"]
    a = bt["assumptions"]
    rt = 2 * a["fee_eur_mwh_per_leg"] + a["slippage_eur_mwh"]
    until = ""
    if bt.get("live_start") and pd.Timestamp(tp["to"]) + pd.Timedelta(days=1) == pd.Timestamp(bt["live_start"]):
        until = ", up to the day before B's first live signal"
    L = [f"Backtest {tp['from']} to {tp['to']} ({tp['days']} days){until}: engine walk-forward, "
         f"{_fmt(a['size_mw'])} MW per quarter hour, costs {_fmt(rt, 1)} €/MWh round trip, exit ID-AEP.", ""]
    L += key_table(bt) + [""] + comparison_lines(bt) + [""] + ["**Reading**", ""] + reading(bt) + ["", f"![PnL]({image})", ""]
    if live_start:
        L += [f"Dashed line: B's first live signal ({live_start}). Up to it the lines are the backtest, from it the "
              "live record (`live/ledger.csv`: B and A from the actual signals, always long on the same days' "
              "prices). All numbers in this section are the backtest; the live numbers are under "
              "[Live track record](#live-track-record).", ""]
    rob = bt.get("robustness")
    if rob:
        L += ["**Robustness of B**", "", "| Variant | PnL € | Sharpe | t | t capped ±200 |", "|---|---:|---:|---:|---:|"]
        for k, v in rob.items():
            L.append(f"| {_rob_label(k, v)} | {_fmt(v['net_eur'], 0, True)} | {_fmt(v['sharpe_daily_ann'], 2)} | "
                     f"{_fmt(v['t_daily_hac'], 2)} | {_fmt(v['capped_t'], 2)} |")
        L.append("")
    pv = bt["provenance"]
    eng = (pv.get("engine_commit") or "?")[:7]
    hf = ", ".join(r[:7] for r in pv.get("engine_provenance", {}).get("hf_revisions", []) or []) or "?"
    L.append(f"<sub>Engine {eng}, dataset revision {hf}, code {(pv.get('strats_commit') or '?')[:7]}. "
             "Every number in [reports/REPORT.md](reports/REPORT.md) and `reports/backtest.json`.</sub>")
    return "\n".join(L) + "\n"


def report_markdown(bt: dict) -> str:
    L = ["# Backtest report: B (long-only)", "", readme_results(bt, image="pnl.png"), "## Months", "",
         "| Month | B € | A € | always long € | Engine threshold €/MWh |", "|---|---:|---:|---:|---:|"]
    th = {m["month"]: m["threshold"] for m in bt.get("engine_months", [])}
    for mo, v in sorted(bt["monthly"].items()):
        L.append(f"| {mo} | {_fmt(v.get('B'), 0, True)} | {_fmt(v.get('A'), 0, True)} | {_fmt(v.get('always_long'), 0, True)} | "
                 f"{_fmt(th.get(mo), 0)} |")
    an = bt.get("anatomy", {})
    L += ["", "## The spread", "", anatomy_markdown(an), "| Hour | Mean | Median | Spikes > +200 | Spikes < −200 |",
          "|---:|---:|---:|---:|---:|"]
    for h, r in sorted((int(k), v) for k, v in an.get("by_hour", {}).items()):
        L.append(f"| {h} | {_fmt(r['mean'], 1, True)} | {_fmt(r['median'], 1, True)} | {_fmt(r['up'])} | {_fmt(r['down'])} |")
    L += ["", "## All figures per leg", "", "```json", json.dumps(bt["legs"], indent=1), "```", ""]
    return "\n".join(L)


def run(readme: bool = True) -> str:
    rep = Path(config.REPORTS_DIR)
    bt = json.loads((rep / "backtest.json").read_text())
    daily = pd.read_csv(rep / "daily.csv", index_col="day")
    live = live_daily()
    live_start = bt.get("live_start") if len(live) else None
    chart(daily, bt.get("anatomy", {}), rep / "pnl.png", live=live, live_start=live_start)
    (rep / "REPORT.md").write_text(report_markdown(bt))
    body = readme_results(bt, live_start=live_start)
    if readme:
        update_section(Path(config.README), "RESULTS", body)
        update_section(Path(config.README), "ANATOMY", anatomy_markdown(bt.get("anatomy", {})))
    return body
