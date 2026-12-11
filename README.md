# de-power-strats

Strategy B on top of the spread model from
[de-power-spread](https://github.com/ak16o7/de-power-spread), called the engine here: the
engine's positions with every short set to zero. Same model, same threshold, same size and
costs; nothing is fitted on B. Backtested on the engine's walk-forward, live since 19 October
2026 with a public, timestamped signal every day.

**Why long only.** The spread ID-AEP − day-ahead is slightly negative in the typical quarter
hour but positive on average. The average comes from rare upward spikes in the last minutes of
intraday trading, mostly in the morning and evening ramps. The engine's forecast doesn't capture
those spikes, so every short carries a risk the forecast doesn't see.

<!-- ANATOMY:START -->
All 36,768 quarter hours from 2025-10-01 to 2026-10-18:

| ID-AEP − DA | €/MWh |
|---|---:|
| Mean | +3.49 |
| **Median** | **-1.17** |
| Mean without the outer 5 % on each side | -0.32 |
| Mean of quarter hours with \|spread\| ≤ 100 €/MWh | -1.19 |
| Share of quarter hours with ID-AEP > DA | 48 % |
| Share of the top 1 % in the sum of all spreads | **136 %** |

Spikes above +200 €/MWh: 294 quarter hours on 94 days; below −200 €/MWh: 69. They cluster in the ramp hours (chart in the backtest section).

<!-- ANATOMY:END -->

## How it trades

| | |
|---|---|
| Decision | 11:00 on D-1, before day-ahead gate closure at 12:00 |
| Position | B = max(A, 0) per quarter hour, where A is the engine's position (−10, 0 or +10 MW) |
| Entry / exit | day-ahead price / ID-AEP |
| Costs | 0.25 €/MWh per leg plus 1.0 €/MWh slippage, 1.5 €/MWh round trip |
| Model | the engine's, unchanged: gradient boosting on weather forecasts, monthly walk-forward |

## Backtest

Hypothetical: B applied to the engine's walk-forward positions on the months before B's first
live signal. The rule was chosen after looking at the engine's backtest, so this shows what it
would have done, not that it works.

<!-- RESULTS:START -->
2026-01-01 to 2026-10-18, 291 delivery days, on the engine's walk-forward positions. 10 MW per quarter hour, costs 1.5 €/MWh round trip, exit at the ID-AEP.

![Backtest PnL](reports/pnl.png)

| | **B: long-only** | A: engine (long/short) | Always long |
|---|---:|---:|---:|
| Net PnL € | +140,667 | +135,156 | +206,818 |
| € per MWh | +5.87 | +3.61 | +2.96 |
| t-stat (daily, Newey-West) | 2.35 | 1.79 | 1.50 |
| Sharpe (daily, annualized) | 2.67 | 2.00 | 2.01 |
| Max drawdown € | -29,034 | -59,881 | -129,624 |
| Net PnL €, spread capped ±200 | +77,340 | +141,498 | +18,543 |

B minus A in daily PnL at equal risk: t 0.80, with the spread capped at ±200 t -1.49. B's best day (2026-09-01) alone brings +22,540 €; without its 10 best days +13,239 € remain.

Every leg, months, sensitivity and the spread by hour: [reports/REPORT.md](reports/REPORT.md).

<!-- RESULTS:END -->

## Live track record

Actual signals: every day at 11:22 a GitHub Action takes the signal the engine published, sets
the shorts to zero and commits it to [`signals/`](signals) before the auction. If the engine's
signal is still missing at 11:35, the engine is run here instead; those days are marked. Once
the ID-AEP is published, B and A are settled with the engine's PnL function
([`live/ledger.csv`](live/ledger.csv)). Until 30 November 2026 A was computed here a few minutes
after the engine instead of taken from its published signal; on one day that changed a single
quarter hour (−201 €).

**Evaluation, fixed before the first live signal** ([`strats/config.py`](strats/config.py)):
after 120 counted days, B replaces A only if B beats A at equal risk with t > 1, both as is and
with the spread capped at ±200 €/MWh, and B's max drawdown is no worse than A's. B stops early
if its cumulative live PnL falls below the 5 % quantile of the backtest over the same number of
days.

<!-- LIVE:START -->
53 days settled (2026-10-19 to 2026-12-10). B without its best day (2026-12-07, +207,152 €): +14,655 €.

| | B: long-only | A: engine (reference) | A's shorts | Always long |
|---|---:|---:|---:|---:|
| Net € | **+221,806** (+74.81 €/MWh) | +207,984 | -13,823 | +237,310 |
| Spread capped ±200 €/MWh | +31,708 | +12,590 | | |
| Days in profit | 14 of 53 | 17 of 53 | | |

Stop line after 53 days (5 % quantile of the backtest over periods of the same length): -16,822 €, not reached.
Pre-registered evaluation after 120 counted days: 53 of 120.

| Delivery day | Signal ready (UTC) | Long quarter hours | B € | A € | Always long € | B cumulative € |
|---|---|---:|---:|---:|---:|---:|
| 2026-11-27 | 2026-11-26 09:54 | 0 | +0 | +0 | -3,089 | +12,441 |
| 2026-11-28 | 2026-11-27 09:54 | 0 | +0 | -1,004 | +7,922 | +12,441 |
| 2026-11-29 | 2026-11-28 09:54 | 0 | +0 | +0 | +2,305 | +12,441 |
| 2026-11-30 | 2026-11-29 09:54 | 0 | +0 | +0 | +4,993 | +12,441 |
| 2026-12-01 | 2026-11-30 09:54 | 1 | +118 | -4,804 | +6,650 | +12,560 |
| 2026-12-02 | 2026-12-01 09:54 | 24 | +2,232 | -249 | +7,158 | +14,792 |
| 2026-12-03 | 2026-12-02 09:54 | 21 | +689 | +17,095 | -14,616 | +15,481 |
| 2026-12-04 | 2026-12-03 09:54 | 33 | -4,180 | +14,036 | -27,869 | +11,301 |
| 2026-12-05 | 2026-12-04 09:54 | 31 | +850 | -11,859 | +16,306 | +12,152 |
| 2026-12-06 | 2026-12-05 09:54 | 35 | +2,564 | +225 | +7,976 | +14,715 |
| 2026-12-07 | 2026-12-06 09:55 | 95 | +207,152 | +207,152 | +207,770 | +221,867 |
| 2026-12-08 | 2026-12-07 09:54 | 1 | +2 | -7,517 | +7,922 | +221,869 |
| 2026-12-09 | 2026-12-08 10:24 | 2 | +58 | -8,261 | +12,228 | +221,927 |
| 2026-12-10 | 2026-12-09 10:24 | 7 | -120 | +2,601 | -4,232 | +221,806 |

Waiting for ID-AEP: 2026-12-11, 2026-12-12

<!-- LIVE:END -->

## Limitations

- **The ID-AEP is not a price you can trade at.** It measures the last 500 MW before delivery,
  exactly where the spikes happen. Real execution over the last hours would catch only part of
  them.
- **B lives on a few spike days.** Many small losing days, a few big winning ones. More
  flexibility in the system (batteries) can dampen the spikes.
- **Everything the engine's README says about the model applies here too.**

## Reproduce

```bash
git clone --recursive https://github.com/ak16o7/de-power-strats
cd de-power-strats
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt

python -m pytest                        # synthetic data, no network
python -m strats fetch --full           # prices since 2025-10-01 (free sources without API keys)
python -m strats backtest --robustness  # engine walk-forward, B, report, README
python -m strats verify                 # rerun the backtest and compare every number
```

The engine is a git submodule at a fixed commit; it reads a fixed revision of the weather
dataset, and packages are pinned, so the backtest gives the same numbers every time. A GitHub
Action checks that weekly.
