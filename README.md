# de-power-strats

Trading strategies on top of the spread model from
[de-power-spread](https://github.com/ak16o7/de-power-spread) (the engine from here on).
This repo holds **strategy B, long-only**: the engine's positions as they are, with every
short set to zero. Backtested on the engine's walk-forward, live since October 2026 with a
public, timestamped signal before each auction.

The reasoning comes from how the spread behaves, not from a better model. ID-AEP measures the
last 500 MW before trading closes, and that is where scarcity spikes happen, almost always
upwards. A short sells those spikes without being paid for it, because the engine's forecast
doesn't capture the spike tail.

## Hypothesis

The spread ID-AEP − DA is slightly negative in the typical quarter hour and positive on
average. The average comes from a very small share of quarter hours:

<!-- ANATOMY:START -->
All 43,684 quarter hours from 2025-10-01 to 2026-12-31:

| ID-AEP − DA | €/MWh |
|---|---:|
| Mean | +4.82 |
| **Median** | **-1.32** |
| Mean without the outer 5 % on each side | -0.36 |
| Mean of quarter hours with \|spread\| ≤ 100 €/MWh | -1.30 |
| Share of quarter hours with ID-AEP > DA | 47 % |
| Share of the top 1 % in the sum of all spreads | **127 %** |

Spikes above +200 €/MWh: 370 quarter hours on 112 days; below −200 €/MWh: 112. They cluster in the ramp hours (chart below).

<!-- ANATOMY:END -->

- **Mechanics:** In the ramp hours (morning, evening) scarce flexible capacity meets the
  thinnest part of intraday trading just before gate closure. ID-AEP measures exactly that
  part. Downward spikes exist too (solar surplus at midday), but they are much rarer and
  smaller.
- **What that means for shorts:** The engine estimates the expected value on a winsorized
  target (1 %/99 %). A short with a forecast edge of a few €/MWh therefore carries upside risk
  that isn't in the forecast, and at a fixed 10 MW it hits in full.
- **What B is:** the same forecast with a different risk profile. Right-skewed: many small
  losing days, a few big winning days. B is not a better forecast and not proof of an edge;
  the numbers below show where B wins and where it doesn't.

## Definition

| | |
|---|---|
| Decision | 11:00 D-1, before the day-ahead auction (SDAC, gate closure 12:00) |
| Position per quarter hour | B = max(A, 0), with A ∈ {−1, 0, +1} × 10 MW from the engine |
| Entry / exit | Day-ahead price / ID-AEP (benchmark, not tradable) |
| Costs | 0.25 €/MWh per leg + 1.0 €/MWh slippage = 1.5 €/MWh round trip |
| Model, features, threshold | unchanged from the engine (submodule `engine`, pinned commit): gradient boosting, mean of 5 fits, monthly walk-forward, threshold chosen monthly on 28 validation days |

The engine picks the threshold for A; B takes it over without re-optimizing it for itself.
Nothing is fitted on B's results. The PnL function, the availability filter and the data
guard are the engine's.

## Results

<!-- RESULTS:START -->
Backtest 2026-01-01 to 2026-10-18 (291 days), up to the day before B's first live signal: engine walk-forward, 10 MW per quarter hour, costs 1.5 €/MWh round trip, exit ID-AEP.

| | **B: long-only** | A: engine | always long |
|---|---:|---:|---:|
| Net PnL € | +140,667 | +135,156 | +206,818 |
| Volume MWh | 23,978 | 37,422 | 69,830 |
| €/MWh | +5.87 | +3.61 | +2.96 |
| Sharpe p.a. (daily) | 2.67 | 2.00 | 2.01 |
| t (HAC, daily) | 2.35 | 1.79 | 1.50 |
| Max drawdown € | -29,034 | -59,881 | -129,624 |
| Worst day € | -25,716 | -31,955 | -48,138 |
| Break-even slippage €/MWh | 6.9 | 4.6 | 4.0 |
| Spread capped ±200 €/MWh: PnL € (t) | +77,340 (2.43) | +141,498 (3.28) | +18,543 (0.21) |
| Spread capped ±100 €/MWh: PnL € (t) | +36,869 (1.34) | +111,223 (3.13) | -65,790 (-0.86) |
| Without the 10 best days € | +13,239 | -1,212 | -16,253 |
| The 10 best quarter hours € | +56,008 | +56,008 | +77,833 |
| Sharpe 1st / 2nd half | -0.24 / 4.59 | 0.52 / 2.88 | 0.27 / 3.72 |
| Months in profit | 5 of 10 | 6 of 10 | 7 of 10 |

- **Decomposition:** A = B + A's shorts. The shorts alone: -5,511 € on 13,445 MWh (t -0.10).
- **B vs. A:** +19 €/day; at equal risk t = 0.80; Sharpe difference +0.67, block bootstrap P(Sharpe B > A) = 0.74, 90 % interval [-0.96, 2.31].
- **B vs. A, spread capped ±200 €/MWh:** at equal risk t = -1.49, P(Sharpe B > A) = 0.07.
- **B vs. always long:** at equal risk t = 0.62; P(Sharpe B > always long) = 0.78, 90 % interval [-0.83, 2.12].

**Reading**

- Uncapped, B has the higher Sharpe (2.67 vs. 2.00); with the spread capped, A does (3.80 vs. 2.40). So B wins on the spike tail, A on the normal quarter hours. Which view counts depends on whether the ID-AEP spike prices can actually be captured.
- Concentration: without its 10 best days B keeps +13,239 € (9 % of the profit). The profile is right-skewed: many small losing days, a few big winning days.
- The unconditional long premium (always long: Sharpe 2.01, capped ±200: +18,543 €) is almost entirely spike premium. B filters it with the engine's forecasts: capped at ±200, B keeps +77,340 €.

![PnL](reports/pnl.png)

Dashed line: B's first live signal (2026-10-19). Up to it the lines are the backtest, from it the live record (`live/ledger.csv`: B and A from the actual signals, always long on the same days' prices). All numbers in this section are the backtest; the live numbers are under [Live track record](#live-track-record).

**Robustness of B**

| Variant | PnL € | Sharpe | t | t capped ±200 |
|---|---:|---:|---:|---:|
| fixed threshold 2 €/MWh | +137,336 | 2.00 | 1.66 | 1.89 |
| fixed threshold 5 €/MWh | +123,005 | 2.07 | 1.76 | 2.03 |
| fixed threshold 10 €/MWh | +107,319 | 2.35 | 2.04 | 2.53 |
| B, retrained with different random seeds | +126,529 | 1.89 | 1.59 | 2.00 |
| A, retrained with different random seeds | +105,627 | 1.35 | 1.21 | 3.00 |

<sub>Engine 4633ec8, dataset revision 26ab842, code 963c3de. Every number in [reports/REPORT.md](reports/REPORT.md) and `reports/backtest.json`.</sub>

<!-- RESULTS:END -->

Decomposition: A = B + A's shorts. "Always long" measures the spread's unconditional long
premium; the capped values show the result without the spike tail.

## Context and limitations

- **No out-of-sample evidence.** The rule was set after analysing A's backtest. B's backtest
  shows what the rule would have done on this data, but it proves nothing. Only the live
  track record below counts.
- **Depends on the spike tail.** In the backtest to October 2026, B beat A uncapped but not
  with the spread capped (see the reading above). Whether ID-AEP spike prices can actually be
  captured is open: the index isn't tradable and measures the last 500 MW. Real execution
  over the last trading hours (ID1/ID3) would miss part of it.
- **Concentrated and regime-dependent.** A large part of the PnL comes from a few days. The
  long premium wasn't there in every month, and more flexibility in the system (batteries)
  can dampen scarcity spikes.
- **Not significant against A.** In the backtest to October 2026 the paired comparison
  against A stayed below t = 2.
- **Backtest period and data.** The backtest ends the day before B's first live signal; from
  then on the live record is the result, and no day traded live is simulated again. It reads
  one fixed revision of the engine's weather dataset, so the weekly rerun gives the same numbers
  (revision in the footer under the results).
- Same as the engine: a signal, not a trading system; no portfolio context, no intraday
  auctions.

## Pre-registered live evaluation

Fixed before B's first live signal (commit time of this section) and not changed since; the
values are in [`strats/config.py`](strats/config.py).

- **Start:** the first signal after this commit. Every delivery day counts whose signal was
  ready before 11:50; days without a signal are listed, not backfilled.
- **Evaluation after 120 counted days.** B replaces A only if B reaches t > 1 against A at
  equal risk, both uncapped **and** with the spread capped at ±200 €/MWh, and B's max
  drawdown is no worse than A's. Otherwise A stays.
- **Stop:** If B's cumulative live PnL falls below the 5 % quantile of backtest sums over the
  same number of days, B is shut down.

## Live track record

- **Schedule:** Every day at 11:22 an external scheduler starts the GitHub Action via the API
  (11:37 as backup, 18:35 for settlement). Since 8 Dec 2026 the engine publishes its signal
  only around 11:17 (run at 11:15, backup 11:30), so that it sees the same data as its
  backtest. The action takes the signal the engine published itself (`signals/` in
  de-power-spread), sets the shorts to zero and commits to `signals/` (`side` = B,
  `side_engine` = A). That makes A, quarter hour by quarter hour, the engine's live record.
  Push time and run log show that the signal existed before gate closure.
- **Fallback:** If the engine's signal is still missing at 11:35, the action runs the engine
  itself, with its stored monthly model if there is one. Those days are marked in the ledger
  (`engine_source = own_run`) and in the live block below. Until 30 Nov 2026 A was always
  computed here, a few minutes after the engine and so partly on newer data; on 17 Nov 2026
  A differed from the engine's record in one quarter hour because of that (−201 €).
- **Settlement:** once ID-AEP is published, with the engine's PnL function, together with A,
  A's shorts, always long and the capped values (`live/ledger.csv`).
- **Parity with the backtest:** every Sunday the signals of the past week are recomputed with
  the engine's backtest code on the data each signal saw (dataset revisions recorded in the
  signal's `.json`), shorts set to zero. The run fails if a single position of A or B differs
  (`reports/parity.json`). Checked from delivery day 9 Dec 2026, the engine's first signal after
  its last implementation fix.

<!-- LIVE:START -->
69 days settled (2026-10-19 to 2026-12-29). B without its best day (2026-12-07, +207,152 €): +315 €.

| | B: long-only | A: engine (reference) | A's shorts | Always long |
|---|---:|---:|---:|---:|
| Net € | **+207,466** (+50.66 €/MWh) | +204,966 | -2,500 | +185,530 |
| Spread capped ±200 €/MWh | +17,368 | +9,875 | | |
| Days in profit | 19 of 69 | 23 of 69 | | |

Stop line after 69 days (5 % quantile of the backtest over periods of the same length): -18,075 €, not reached.
Pre-registered evaluation after 120 counted days: 69 of 120.

| Delivery day | Signal ready (UTC) | Long quarter hours | B € | A € | Always long € | B cumulative € |
|---|---|---:|---:|---:|---:|---:|
| 2026-12-13 | 2026-12-12 10:24 | 27 | +285 | +2,017 | -1,294 | +220,288 |
| 2026-12-14 | 2026-12-13 10:24 | 38 | -1,363 | -1,323 | -5,276 | +218,925 |
| 2026-12-15 | 2026-12-14 10:24 | 41 | -1,827 | -1,021 | -4,858 | +217,098 |
| 2026-12-16 | 2026-12-15 10:24 | 15 | -1,225 | +1,402 | -9,435 | +215,873 |
| 2026-12-18 | 2026-12-17 10:24 | 37 | +431 | -1,299 | +4,599 | +216,304 |
| 2026-12-19 | 2026-12-18 10:24 | 14 | +97 | -197 | -473 | +216,401 |
| 2026-12-20 | 2026-12-19 10:24 | 15 | -819 | -130 | -3,864 | +215,582 |
| 2026-12-21 | 2026-12-20 10:24 | 13 | -507 | +725 | -4,147 | +215,075 |
| 2026-12-22 | 2026-12-21 10:39 | 10 | +582 | +1,346 | -296 | +215,657 |
| 2026-12-23 | 2026-12-22 10:24 | 21 | +118 | -2,266 | +260 | +215,775 |
| 2026-12-24 | 2026-12-23 10:39 | 32 | -1,005 | -358 | -2,724 | +214,770 |
| 2026-12-25 | 2026-12-24 10:23 | 37 | -2,388 | -1,395 | -5,431 | +212,382 |
| 2026-12-28 | 2026-12-27 10:33 | 74 | -3,070 | -1,065 | -5,461 | +209,312 |
| 2026-12-29 | 2026-12-28 10:24 | 62 | -1,846 | -3,088 | -220 | +207,466 |

No signal on 2026-12-30: no run completed in the signal window. No signal on 2026-12-17: blocked by the data check at the decision time, no known spread history (ID-AEP of 2026-12-14 missing). No signal on 2026-12-26: blocked by the data check at the decision time, no day-ahead prices of 2026-12-25. No signal on 2026-12-27: blocked by the data check at the decision time, no day-ahead prices of 2026-12-26. No signal on 2026-12-31: blocked by the data check at the decision time, no day-ahead prices of 2026-12-30. No signal on 2027-01-02: blocked by the data check at the decision time, no day-ahead prices of 2027-01-01. No signal on 2027-01-03: blocked by the data check at the decision time, no day-ahead prices of 2027-01-02.

Waiting for ID-AEP: 2027-01-01

<!-- LIVE:END -->

## Reproduction

```bash
git clone --recursive https://github.com/ak16o7/de-power-strats
cd de-power-strats
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt

python -m pytest                       # synthetic data, no network
python -m strats fetch --full          # data since 2025-10-01 (free sources if no API keys)
python -m strats backtest --robustness # engine walk-forward, B and decomposition -> reports/, README
python -m strats parity                # last week's signals against the backtest code
```

- **Code:** `strats/rule.py` (the rule, two lines), `strats/analysis.py` (backtest and
  decomposition), `strats/live.py` (signal, settlement, evaluation), `strats/parity.py`,
  `strats/report.py`.
- **Engine:** submodule `engine` at a pinned commit. An engine update changes the forecasts
  and is documented as its own commit with a new backtest.
- **Operations:** workflows in `.github/workflows`, started from outside through the
  `workflow_dispatch` API: `Live` (signal 11:22, backup 11:37, settlement 18:35), `Backtest`
  (Sundays 08:00: backtest on its fixed data, live record on the chart up to the newest day,
  parity check; results block in the README), `CI`. Optional secrets as for the engine
  (`ENTSOE_API_KEY`, `NTP_CLIENT_ID`, `NTP_CLIENT_SECRET`).
