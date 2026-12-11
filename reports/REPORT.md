# Backtest report: B (long-only), hypothetical

2026-01-01 to 2026-10-18, 291 delivery days, on the engine's walk-forward positions. 10 MW per quarter hour, costs 1.5 €/MWh round trip, exit at the ID-AEP.

![Backtest PnL](pnl.png)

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

## Months

| Month | B € | A € | Always long € | Engine threshold €/MWh |
|---|---:|---:|---:|---:|
| 2026-01 | -106 | -5,826 | +90,106 | 30 |
| 2026-02 | -502 | -502 | -13,658 | 30 |
| 2026-03 | -1,329 | +13,837 | -25,538 | 15 |
| 2026-04 | -8,710 | -6,847 | -49,881 | 10 |
| 2026-05 | +15,178 | +17,300 | +22,249 | 10 |
| 2026-06 | +29,082 | +31,015 | +30,469 | 2 |
| 2026-07 | +18,648 | +32,735 | +1,952 | 2 |
| 2026-08 | +32,285 | +6,295 | +95,796 | 5 |
| 2026-09 | +60,013 | +65,208 | +47,698 | 2 |
| 2026-10 | -3,891 | -18,061 | +7,627 | 2 |

## Sensitivity

| | Net € | Sharpe | t | t, spread capped ±200 |
|---|---:|---:|---:|---:|
| B, fixed threshold 2 €/MWh | +137,336 | 2.00 | 1.66 | 1.89 |
| B, fixed threshold 5 €/MWh | +123,005 | 2.07 | 1.76 | 2.03 |
| B, fixed threshold 10 €/MWh | +107,319 | 2.35 | 2.04 | 2.53 |
| B, other random seeds (5–9) | +126,529 | 1.89 | 1.59 | 2.00 |
| A, other random seeds (5–9) | +105,627 | 1.35 | 1.21 | 3.00 |

## The spread by hour

| Hour | Mean | Median | Spikes > +200 | Spikes < −200 |
|---:|---:|---:|---:|---:|
| 0 | +3.4 | -0.3 | 2 | 0 |
| 1 | +5.0 | +1.3 | 3 | 0 |
| 2 | +3.7 | +0.4 | 3 | 0 |
| 3 | +4.3 | +0.6 | 2 | 0 |
| 4 | +2.8 | +0.5 | 0 | 0 |
| 5 | +0.7 | -0.6 | 0 | 0 |
| 6 | -2.0 | -2.7 | 1 | 0 |
| 7 | +1.4 | -2.1 | 11 | 2 |
| 8 | +7.2 | -3.6 | 19 | 1 |
| 9 | +6.1 | +0.2 | 12 | 0 |
| 10 | +12.8 | +2.3 | 25 | 0 |
| 11 | +10.4 | +0.5 | 15 | 3 |
| 12 | +7.1 | +0.4 | 14 | 3 |
| 13 | +3.4 | +0.2 | 7 | 5 |
| 14 | -2.3 | +0.8 | 5 | 4 |
| 15 | -2.2 | -1.1 | 4 | 4 |
| 16 | -5.4 | -3.3 | 4 | 2 |
| 17 | -3.0 | -5.9 | 17 | 3 |
| 18 | -1.7 | -9.0 | 18 | 4 |
| 19 | +1.4 | -10.3 | 36 | 20 |
| 20 | +8.9 | -6.1 | 35 | 8 |
| 21 | +10.7 | -3.9 | 39 | 7 |
| 22 | +7.9 | -1.7 | 15 | 3 |
| 23 | +3.4 | -0.2 | 7 | 0 |

<sub>Engine b4d7dea, weather data @ 26ab8421347f, code 90f1d95.</sub>
