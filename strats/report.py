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


def chart(daily: pd.DataFrame, an: dict, out: Path) -> None:
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 7.2), gridspec_kw={"height_ratios": [3, 2]}, facecolor=SURFACE)
    x = pd.to_datetime(daily.index)
    for k, color, ls, lw in (("always_long", INK2, "--", 1.2), ("A", INK, "-", 1.4), ("B", BLUE, "-", 2.0)):
        ax1.plot(x, daily[k].cumsum() / 1e3, color=color, ls=ls, lw=lw, label=NAMES[k])
    ax1.axhline(0, color=GRID, lw=1)
    ax1.set_ylabel("cumulative net PnL, k€")
    ax1.set_title("Backtest: 10 MW per quarter hour, exit ID-AEP, after costs", loc="left", fontsize=11, color=INK)
    ax1.legend(frameon=False, loc="upper left")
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
        "(chart in the backtest section).", ""])


def _rob_label(key: str, v: dict) -> str:
    if key.startswith("threshold_"):
        return f"B, fixed threshold {key.split('_', 1)[1]} €/MWh"
    if key.startswith("seeds_"):
        seeds = f"{config.ROBUST_SEEDS[0]}–{config.ROBUST_SEEDS[-1]}"
        return f"{key.split('_', 1)[1]}, other random seeds ({seeds})"
    return v.get("label", key)


def _setup_line(bt: dict) -> str:
    tp, a = bt["test_period"], bt["assumptions"]
    rt = 2 * a["fee_eur_mwh_per_leg"] + a["slippage_eur_mwh"]
    return (f"{tp['from']} to {tp['to']}, {tp['days']} delivery days, on the engine's walk-forward positions. "
            f"{_fmt(a['size_mw'])} MW per quarter hour, costs {_fmt(rt, 1)} €/MWh round trip, exit at the ID-AEP.")


def _headline_table(bt: dict) -> list[str]:
    L, c = bt["legs"], bt["capped"]
    ks = ("B", "A", "always_long")
    cp = str(int(config.CAPS[0]))
    return ["| | **B: long-only** | A: engine (long/short) | Always long |", "|---|---:|---:|---:|",
            _row("Net PnL €", [_fmt(L[k]["net_eur"], 0, True) for k in ks]),
            _row("€ per MWh", [_fmt(L[k]["eur_per_mwh"], 2, True) for k in ks]),
            _row("t-stat (daily, Newey-West)", [_fmt(L[k]["t_daily_hac"], 2) for k in ks]),
            _row("Sharpe (daily, annualized)", [_fmt(L[k]["sharpe_daily_ann"], 2) for k in ks]),
            _row("Max drawdown €", [_fmt(L[k]["max_drawdown_eur"], 0, True) for k in ks]),
            _row(f"Net PnL €, spread capped ±{cp}", [_fmt(c[k][cp]["net_eur"], 0, True) for k in ks])]


def _summary_line(bt: dict) -> str:
    P, L = bt["paired"], bt["legs"]
    cp = str(int(config.CAPS[0]))
    pa, pc = P["B_vs_A"], P[f"B_vs_A_capped_{cp}"]
    s = (f"B minus A in daily PnL at equal risk: t {_fmt(pa['t_equal_risk'], 2)}, with the spread capped at ±{cp} "
         f"t {_fmt(pc['t_equal_risk'], 2)}.")
    best = L["B"].get("best_day")
    if best:
        s += (f" B's best day ({best['day']}) alone brings {_fmt(best['net_eur'], 0, True)} €; without its "
              f"{config.BEST_DAYS} best days {_fmt(L['B']['without_best_days_eur'], 0, True)} € remain.")
    else:
        s += f" Without its {config.BEST_DAYS} best days B keeps {_fmt(L['B']['without_best_days_eur'], 0, True)} €."
    return s


def readme_results(bt: dict, image: str = "reports/pnl.png") -> str:
    L = [_setup_line(bt), "", f"![Backtest PnL]({image})", "", *_headline_table(bt), "", _summary_line(bt), "",
         "Every leg, months, sensitivity and the spread by hour: [reports/REPORT.md](reports/REPORT.md)."]
    return "\n".join(L) + "\n"


def report_markdown(bt: dict) -> str:
    L = ["# Backtest report: B (long-only), hypothetical", "", _setup_line(bt), "", "![Backtest PnL](pnl.png)", "",
         *key_table(bt), "", *comparison_lines(bt), "", "## Months", "",
         "| Month | B € | A € | Always long € | Engine threshold €/MWh |", "|---|---:|---:|---:|---:|"]
    th = {m["month"]: m["threshold"] for m in bt.get("engine_months", [])}
    for mo, v in sorted(bt["monthly"].items()):
        L.append(f"| {mo} | {_fmt(v.get('B'), 0, True)} | {_fmt(v.get('A'), 0, True)} | {_fmt(v.get('always_long'), 0, True)} | "
                 f"{_fmt(th.get(mo), 0)} |")
    rob = bt.get("robustness")
    if rob:
        L += ["", "## Sensitivity", "", "| | Net € | Sharpe | t | t, spread capped ±200 |", "|---|---:|---:|---:|---:|"]
        for k, v in rob.items():
            L.append(f"| {_rob_label(k, v)} | {_fmt(v['net_eur'], 0, True)} | {_fmt(v['sharpe_daily_ann'], 2)} | "
                     f"{_fmt(v['t_daily_hac'], 2)} | {_fmt(v['capped_t'], 2)} |")
    an = bt.get("anatomy", {})
    L += ["", "## The spread by hour", "", "| Hour | Mean | Median | Spikes > +200 | Spikes < −200 |",
          "|---:|---:|---:|---:|---:|"]
    for h, r in sorted((int(k), v) for k, v in an.get("by_hour", {}).items()):
        L.append(f"| {h} | {_fmt(r['mean'], 1, True)} | {_fmt(r['median'], 1, True)} | {_fmt(r['up'])} | {_fmt(r['down'])} |")
    pv = bt["provenance"]
    hf = ", ".join(r[:12] for r in pv.get("engine_provenance", {}).get("hf_revisions", []) or []) or "?"
    L += ["", f"<sub>Engine {(pv.get('engine_commit') or '?')[:7]}, weather data @ {hf}, "
              f"code {(pv.get('strats_commit') or '?')[:7]}.</sub>", ""]
    return "\n".join(L)


def track(out: Path | None = None) -> dict:
    """Redraw reports/track.png: B's frozen backtest (reports/daily.csv), then its live record."""
    from dps.report import track_chart
    rep = Path(config.REPORTS_DIR)
    daily = pd.read_csv(rep / "daily.csv", index_col="day")["B"]
    lp = Path(config.LIVE_DIR) / "ledger.csv"
    ledger = (pd.read_csv(lp, dtype={"day": str}).rename(columns={"net_b": "net_eur"}) if lp.is_file()
              else pd.DataFrame(columns=["day", "late", "net_eur"]))
    bt = json.loads((rep / "backtest.json").read_text())
    shim = {"strategies": {"model": {"t_daily_hac": bt["legs"]["B"]["t_daily_hac"]}}}
    return track_chart(daily, ledger, out or rep / "track.png", config.LIVE_START, shim,
                       title="Strategy B (long-only): backtest, then live")


def run(readme: bool = True) -> str:
    rep = Path(config.REPORTS_DIR)
    bt = json.loads((rep / "backtest.json").read_text())
    daily = pd.read_csv(rep / "daily.csv", index_col="day")
    chart(daily, bt.get("anatomy", {}), rep / "pnl.png")
    (rep / "REPORT.md").write_text(report_markdown(bt))
    body = readme_results(bt)
    if readme:
        update_section(Path(config.README), "RESULTS", body)
        update_section(Path(config.README), "ANATOMY", anatomy_markdown(bt.get("anatomy", {})))
    return body
