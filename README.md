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
All 41,284 quarter hours from 2025-10-01 to 2026-12-05:

| ID-AEP − DA | €/MWh |
|---|---:|
| Mean | +3.17 |
| **Median** | **-1.13** |
| Mean without the outer 5 % on each side | -0.19 |
| Mean of quarter hours with \|spread\| ≤ 100 €/MWh | -1.05 |
| Share of quarter hours with ID-AEP > DA | 48 % |
| Share of the top 1 % in the sum of all spreads | **142 %** |

Spikes above +200 €/MWh: 325 quarter hours on 106 days; below −200 €/MWh: 112. They cluster in the ramp hours (chart below).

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
Test period 2026-01-01 to 2026-12-04 (338 days), engine walk-forward, 10 MW per quarter hour, costs 1.5 €/MWh round trip, exit ID-AEP. As of 2026-12-06.

| | **B: long-only** | A: engine | always long |
|---|---:|---:|---:|
| Net PnL € | +152,066 | +156,016 | +196,159 |
| Volume MWh | 25,560 | 38,655 | 81,120 |
| €/MWh | +5.95 | +4.04 | +2.42 |
| Sharpe p.a. (daily) | 2.54 | 2.05 | 1.61 |
| t (HAC, daily) | 2.40 | 1.99 | 1.30 |
| Max drawdown € | -31,372 | -69,591 | -129,624 |
| Worst day € | -25,713 | -30,488 | -48,138 |
| Break-even slippage €/MWh | 7.0 | 5.0 | 3.4 |
| Spread capped ±200 €/MWh: PnL € (t) | +89,316 (2.43) | +154,778 (3.32) | +10,323 (0.10) |
| Spread capped ±100 €/MWh: PnL € (t) | +46,002 (1.42) | +116,902 (3.02) | -76,180 (-0.85) |
| Without the 10 best days € | +15,856 | +5,512 | -26,913 |
| The 10 best quarter hours € | +56,008 | +56,008 | +77,833 |
| Sharpe 1st / 2nd half | 0.66 / 3.86 | 1.37 / 2.55 | 0.65 / 2.47 |
| Months in profit | 7 of 12 | 7 of 12 | 7 of 12 |

- **Decomposition:** A = B + A's shorts. The shorts alone: +3,950 € on 13,095 MWh (t 0.07).
- **B vs. A:** -12 €/day; at equal risk t = 0.65; Sharpe difference +0.49, block bootstrap P(Sharpe B > A) = 0.70, 90 % interval [-0.94, 1.94].
- **B vs. A, spread capped ±200 €/MWh:** at equal risk t = -1.45, P(Sharpe B > A) = 0.07.
- **B vs. always long:** at equal risk t = 0.92; P(Sharpe B > always long) = 0.86, 90 % interval [-0.46, 2.37].

**Reading**

- Uncapped, B has the higher Sharpe (2.54 vs. 2.05); with the spread capped, A does (3.42 vs. 2.26). So B wins on the spike tail, A on the normal quarter hours. Which view counts depends on whether the ID-AEP spike prices can actually be captured.
- Concentration: without its 10 best days B keeps +15,856 € (10 % of the profit). The profile is right-skewed: many small losing days, a few big winning days.
- The unconditional long premium (always long: Sharpe 1.61, capped ±200: +10,323 €) is almost entirely spike premium. B filters it with the engine's forecasts: capped at ±200, B keeps +89,316 €.

![PnL](reports/pnl.png)

**Robustness of B**

| Variant | PnL € | Sharpe | t | t capped ±200 |
|---|---:|---:|---:|---:|
| fixed threshold 2 €/MWh | +142,359 | 1.82 | 1.62 | 1.71 |
| fixed threshold 5 €/MWh | +116,482 | 1.67 | 1.53 | 1.69 |
| fixed threshold 10 €/MWh | +102,160 | 2.01 | 1.87 | 2.23 |
| B, seeds 5–9 | +141,087 | 2.00 | 1.84 | 2.25 |
| A, seeds 5–9 | +152,649 | 1.77 | 1.70 | 3.31 |

<sub>Engine 1c5cfaf, dataset revision e797a81, code 306b9f7. Every number in [reports/REPORT.md](reports/REPORT.md) and `reports/backtest.json`.</sub>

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
- **Data state.** The engine's weather history keeps getting filled in with complete model
  runs. Each addition changes the features for those months and with them the backtest numbers
  of A and B; every number carries the dataset revision (footer under the results). From October
  2026 on the backtest also sees weather data live never had: the previous-runs archive for a
  month only arrives after the month has ended (details in the engine's README). For those
  months the live track record is the reference.
- **Numerical sensitivity.** The engine's result hinges on tiny numerical details: with pandas
  3.0.2 instead of 3.1.2 the same backtest came out at +207.9k instead of +158.8k, because
  differences in the fifth decimal move 9 % of the quarter hours to the other side of the
  threshold. B inherits that. All packages in `requirements.txt` are pinned so the weekly run is
  reproducible; an update is a change of its own, with a new backtest.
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

<!-- LIVE:START -->
52 Tage abgerechnet (2026-10-19 bis 2026-12-09).

| | B: Long-only | A: Engine (Referenz) | A's Shorts | immer long |
|---|---:|---:|---:|---:|
| Netto € | **+221 927** (+75,29 €/MWh) | +205 383 | -16 544 | +241 542 |
| Spread gekappt ±200 €/MWh | +31 828 | +9 989 | | |
| Tage im Plus | 14 von 52 | 16 von 52 | | |

Abbruchgrenze nach 52 Tage (5-%-Quantil des Backtests über gleich lange Zeiträume): -16 680 €, nicht erreicht.
Vorab festgelegte Auswertung nach 120 gezählten Tagen: 52 von 120.

| Liefertag | Signal fertig (UTC) | Long-Viertelstunden | B € | A € | immer long € | B kumuliert € |
|---|---|---:|---:|---:|---:|---:|
| 2026-11-26 | 2026-11-25 09:54 | 0 | +0 | +0 | -1 282 | +12 441 |
| 2026-11-27 | 2026-11-26 09:54 | 0 | +0 | +0 | -3 089 | +12 441 |
| 2026-11-28 | 2026-11-27 09:54 | 0 | +0 | -1 004 | +7 922 | +12 441 |
| 2026-11-29 | 2026-11-28 09:54 | 0 | +0 | +0 | +2 305 | +12 441 |
| 2026-11-30 | 2026-11-29 09:54 | 0 | +0 | +0 | +4 993 | +12 441 |
| 2026-12-01 | 2026-11-30 09:54 | 1 | +118 | -4 804 | +6 650 | +12 560 |
| 2026-12-02 | 2026-12-01 09:54 | 24 | +2 232 | -249 | +7 158 | +14 792 |
| 2026-12-03 | 2026-12-02 09:54 | 21 | +689 | +17 095 | -14 616 | +15 481 |
| 2026-12-04 | 2026-12-03 09:54 | 33 | -4 180 | +14 036 | -27 869 | +11 301 |
| 2026-12-05 | 2026-12-04 09:54 | 31 | +850 | -11 859 | +16 306 | +12 152 |
| 2026-12-06 | 2026-12-05 09:54 | 35 | +2 564 | +225 | +7 976 | +14 715 |
| 2026-12-07 | 2026-12-06 09:55 | 95 | +207 152 | +207 152 | +207 770 | +221 867 |
| 2026-12-08 | 2026-12-07 09:54 | 1 | +2 | -7 517 | +7 922 | +221 869 |
| 2026-12-09 | 2026-12-08 10:24 | 2 | +58 | -8 261 | +12 228 | +221 927 |

Warten auf ID-AEP: 2026-12-10, 2026-12-11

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
```

- **Code:** `strats/rule.py` (the rule, two lines), `strats/analysis.py` (backtest and
  decomposition), `strats/live.py` (signal, settlement, evaluation), `strats/report.py`.
- **Engine:** submodule `engine` at a pinned commit. An engine update changes the forecasts
  and is documented as its own commit with a new backtest.
- **Operations:** workflows in `.github/workflows`, started from outside through the
  `workflow_dispatch` API: `Live` (signal 11:22, backup 11:37, settlement 18:35), `Backtest`
  (Sundays 08:00, results block in the README), `CI`. Optional secrets as for the engine
  (`ENTSOE_API_KEY`, `NTP_CLIENT_ID`, `NTP_CLIENT_SECRET`).
