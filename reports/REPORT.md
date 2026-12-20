# Backtest report: B (long-only)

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

![PnL](pnl.png)

**Robustness of B**

| Variant | PnL € | Sharpe | t | t capped ±200 |
|---|---:|---:|---:|---:|
| fixed threshold 2 €/MWh | +137,336 | 2.00 | 1.66 | 1.89 |
| fixed threshold 5 €/MWh | +123,005 | 2.07 | 1.76 | 2.03 |
| fixed threshold 10 €/MWh | +107,319 | 2.35 | 2.04 | 2.53 |
| B, retrained with different random seeds | +126,529 | 1.89 | 1.59 | 2.00 |
| A, retrained with different random seeds | +105,627 | 1.35 | 1.21 | 3.00 |

<sub>Engine 4633ec8, dataset revision 26ab842, code 80342d6. Every number in [reports/REPORT.md](reports/REPORT.md) and `reports/backtest.json`.</sub>

## Months

| Month | B € | A € | always long € | Engine threshold €/MWh |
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

## The spread

All 42,628 quarter hours from 2025-10-01 to 2026-12-19:

| ID-AEP − DA | €/MWh |
|---|---:|
| Mean | +5.16 |
| **Median** | **-1.12** |
| Mean without the outer 5 % on each side | -0.09 |
| Mean of quarter hours with \|spread\| ≤ 100 €/MWh | -1.07 |
| Share of quarter hours with ID-AEP > DA | 48 % |
| Share of the top 1 % in the sum of all spreads | **121 %** |

Spikes above +200 €/MWh: 369 quarter hours on 111 days; below −200 €/MWh: 112. They cluster in the ramp hours (chart below).

| Hour | Mean | Median | Spikes > +200 | Spikes < −200 |
|---:|---:|---:|---:|---:|
| 0 | +3.9 | -0.1 | 3 | 0 |
| 1 | +4.7 | +1.1 | 3 | 0 |
| 2 | +3.1 | +0.2 | 3 | 0 |
| 3 | +3.6 | +0.5 | 2 | 0 |
| 4 | +2.2 | +0.2 | 0 | 0 |
| 5 | +0.3 | -0.6 | 0 | 0 |
| 6 | -1.1 | -2.5 | 2 | 0 |
| 7 | +0.7 | -2.8 | 13 | 3 |
| 8 | +5.5 | -3.8 | 22 | 5 |
| 9 | +5.3 | +0.1 | 15 | 1 |
| 10 | +10.9 | +1.8 | 28 | 4 |
| 11 | +8.8 | +0.3 | 17 | 3 |
| 12 | +7.3 | +0.5 | 18 | 3 |
| 13 | +5.7 | +0.6 | 12 | 5 |
| 14 | +3.9 | +1.2 | 13 | 5 |
| 15 | +14.9 | -0.5 | 12 | 8 |
| 16 | +3.6 | -3.3 | 9 | 8 |
| 17 | +3.9 | -6.1 | 25 | 11 |
| 18 | +2.0 | -9.1 | 24 | 12 |
| 19 | +3.7 | -9.9 | 45 | 26 |
| 20 | +8.5 | -5.8 | 38 | 8 |
| 21 | +10.4 | -3.3 | 41 | 7 |
| 22 | +8.2 | -1.4 | 17 | 3 |
| 23 | +3.8 | -0.1 | 7 | 0 |

## All figures per leg

```json
{
 "B": {
  "days": 291,
  "days_traded": 226,
  "quarter_hours_traded": 9591,
  "mwh": 23977.5,
  "net_eur": 140667.0,
  "gross_eur": 176633.0,
  "costs_eur": 35966.0,
  "eur_per_mwh": 5.87,
  "hit_rate": 0.464,
  "sharpe_daily_ann": 2.67,
  "t_daily_hac": 2.35,
  "max_drawdown_eur": -29034.0,
  "worst_day_eur": -25716.0,
  "best_day_eur": 22540.0,
  "missing_exit_qh": 0,
  "missing_da_qh": 0,
  "without_best_days_eur": 13239.0,
  "top_qh_net_eur": 56008.0,
  "break_even_slippage_eur_mwh": 6.87,
  "sharpe_first_half": -0.24,
  "sharpe_second_half": 4.59,
  "positive_months": 5,
  "months": 10
 },
 "A": {
  "days": 291,
  "days_traded": 248,
  "quarter_hours_traded": 14969,
  "mwh": 37422.5,
  "net_eur": 135156.0,
  "gross_eur": 191290.0,
  "costs_eur": 56134.0,
  "eur_per_mwh": 3.61,
  "hit_rate": 0.507,
  "sharpe_daily_ann": 2.0,
  "t_daily_hac": 1.79,
  "max_drawdown_eur": -59881.0,
  "worst_day_eur": -31955.0,
  "best_day_eur": 24765.0,
  "missing_exit_qh": 0,
  "missing_da_qh": 0,
  "without_best_days_eur": -1212.0,
  "top_qh_net_eur": 56008.0,
  "break_even_slippage_eur_mwh": 4.61,
  "sharpe_first_half": 0.52,
  "sharpe_second_half": 2.88,
  "positive_months": 6,
  "months": 10
 },
 "A_short": {
  "days": 291,
  "days_traded": 213,
  "quarter_hours_traded": 5378,
  "mwh": 13445.0,
  "net_eur": -5511.0,
  "gross_eur": 14656.0,
  "costs_eur": 20168.0,
  "eur_per_mwh": -0.41,
  "hit_rate": 0.583,
  "sharpe_daily_ann": -0.12,
  "t_daily_hac": -0.1,
  "max_drawdown_eur": -61090.0,
  "worst_day_eur": -31300.0,
  "best_day_eur": 13894.0,
  "missing_exit_qh": 0,
  "missing_da_qh": 0,
  "without_best_days_eur": -69777.0,
  "top_qh_net_eur": 10182.0,
  "break_even_slippage_eur_mwh": 0.59,
  "sharpe_first_half": 1.66,
  "sharpe_second_half": -0.65,
  "positive_months": 6,
  "months": 10
 },
 "always_long": {
  "days": 291,
  "days_traded": 291,
  "quarter_hours_traded": 27932,
  "mwh": 69830.0,
  "net_eur": 206818.0,
  "gross_eur": 311563.0,
  "costs_eur": 104745.0,
  "eur_per_mwh": 2.96,
  "hit_rate": 0.444,
  "sharpe_daily_ann": 2.01,
  "t_daily_hac": 1.5,
  "max_drawdown_eur": -129624.0,
  "worst_day_eur": -48138.0,
  "best_day_eur": 30229.0,
  "missing_exit_qh": 0,
  "missing_da_qh": 0,
  "without_best_days_eur": -16253.0,
  "top_qh_net_eur": 77833.0,
  "break_even_slippage_eur_mwh": 3.96,
  "sharpe_first_half": 0.27,
  "sharpe_second_half": 3.72,
  "positive_months": 7,
  "months": 10
 }
}
```
