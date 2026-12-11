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
Alle 41 284 Viertelstunden von 2025-10-01 bis 2026-12-05:

| ID-AEP − DA | €/MWh |
|---|---:|
| Mittelwert | +3,17 |
| **Median** | **-1,13** |
| Mittelwert ohne die äußersten 5 % je Seite | -0,19 |
| Mittelwert der Viertelstunden mit \|Spread\| ≤ 100 €/MWh | -1,05 |
| Anteil Viertelstunden mit ID-AEP > DA | 48 % |
| Anteil des obersten 1 % an der Summe aller Spreads | **142 %** |

Spikes über +200 €/MWh: 325 Viertelstunden an 106 Tagen; unter −200 €/MWh: 112. Sie häufen sich in den Rampenstunden (Grafik unten).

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
Testzeitraum 2026-01-01 bis 2026-12-04 (338 Tage), Walk-Forward des Engines, 10 MW je Viertelstunde, Kosten 1,5 €/MWh Round Trip, Exit ID-AEP. Stand 2026-12-06.

| | **B: Long-only** | A: Engine | immer long |
|---|---:|---:|---:|
| Netto-PnL € | +152 066 | +156 016 | +196 159 |
| Volumen MWh | 25 560 | 38 655 | 81 120 |
| €/MWh | +5,95 | +4,04 | +2,42 |
| Sharpe p. a. (täglich) | 2,54 | 2,05 | 1,61 |
| t (HAC, täglich) | 2,40 | 1,99 | 1,30 |
| Max. Drawdown € | -31 372 | -69 591 | -129 624 |
| Schlechtester Tag € | -25 713 | -30 488 | -48 138 |
| Break-even-Slippage €/MWh | 7,0 | 5,0 | 3,4 |
| Spread gekappt ±200 €/MWh: PnL € (t) | +89 316 (2,43) | +154 778 (3,32) | +10 323 (0,10) |
| Spread gekappt ±100 €/MWh: PnL € (t) | +46 002 (1,42) | +116 902 (3,02) | -76 180 (-0,85) |
| ohne die 10 besten Tage € | +15 856 | +5 512 | -26 913 |
| die 10 besten Viertelstunden € | +56 008 | +56 008 | +77 833 |
| Sharpe 1. / 2. Hälfte | 0,66 / 3,86 | 1,37 / 2,55 | 0,65 / 2,47 |
| Monate im Plus | 7 von 12 | 7 von 12 | 7 von 12 |

- **Zerlegung:** A = B + A's Shorts. Die Shorts allein: +3 950 € auf 13 095 MWh (t 0,07).
- **B gegen A:** -12 €/Tag; bei gleichem Risiko t = 0,65; Sharpe-Differenz +0,49, Block-Bootstrap P(Sharpe B > A) = 0,70, 90-%-Intervall [-0,94; 1,94].
- **B gegen A, Spread gekappt ±200 €/MWh:** bei gleichem Risiko t = -1,45, P(Sharpe B > A) = 0,07.
- **B gegen immer long:** bei gleichem Risiko t = 0,92; P(Sharpe B > immer long) = 0,86, 90-%-Intervall [-0,46; 2,37].

**Lesart**

- Ungekappt hat B die höhere Sharpe (2,54 gegen 2,05), mit gekapptem Spread A (3,42 gegen 2,26). B gewinnt also über die Spike-Flanke, A über die normalen Viertelstunden. Welche Sicht gilt, hängt davon ab, ob die Spike-Preise des ID-AEP tatsächlich erzielbar sind.
- Konzentration: Ohne seine 10 besten Tage bleiben von B +15 856 € (10 % des Gewinns). Das Profil ist rechtsschief: viele kleine Verlusttage, wenige große Gewinntage.
- Die unbedingte Long-Prämie (immer long: Sharpe 1,61, gekappt ±200: +10 323 €) ist fast vollständig Spike-Prämie. B filtert sie mit den Prognosen des Engines: gekappt ±200 bleibt B bei +89 316 €.

![PnL](reports/pnl.png)

**Robustheit von B**

| Variante | PnL € | Sharpe | t | t gekappt ±200 |
|---|---:|---:|---:|---:|
| feste Schwelle 2 €/MWh | +142 359 | 1,82 | 1,62 | 1,71 |
| feste Schwelle 5 €/MWh | +116 482 | 1,67 | 1,53 | 1,69 |
| feste Schwelle 10 €/MWh | +102 160 | 2,01 | 1,87 | 2,23 |
| B, Seeds 5–9 | +141 087 | 2,00 | 1,84 | 2,25 |
| A, Seeds 5–9 | +152 649 | 1,77 | 1,70 | 3,31 |

<sub>Engine 1c5cfaf, Dataset-Revision e797a81, Code 306b9f7. Alle Zahlen in [reports/REPORT.md](reports/REPORT.md) und `reports/backtest.json`.</sub>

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
  runs, currently for November 2025 to May 2026. Each addition changes the features for those
  months and with them the backtest numbers of A and B; every number carries the dataset
  revision (footer under the results).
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
53 Tage abgerechnet (2026-10-19 bis 2026-12-10).

| | B: Long-only | A: Engine (Referenz) | A's Shorts | immer long |
|---|---:|---:|---:|---:|
| Netto € | **+221 806** (+74,81 €/MWh) | +207 984 | -13 823 | +237 310 |
| Spread gekappt ±200 €/MWh | +31 708 | +12 590 | | |
| Tage im Plus | 14 von 53 | 17 von 53 | | |

Abbruchgrenze nach 53 Tage (5-%-Quantil des Backtests über gleich lange Zeiträume): -16 703 €, nicht erreicht.
Vorab festgelegte Auswertung nach 120 gezählten Tagen: 53 von 120.

| Liefertag | Signal fertig (UTC) | Long-Viertelstunden | B € | A € | immer long € | B kumuliert € |
|---|---|---:|---:|---:|---:|---:|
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
| 2026-12-10 | 2026-12-09 10:24 | 7 | -120 | +2 601 | -4 232 | +221 806 |

Warten auf ID-AEP: 2026-12-11, 2026-12-12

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
