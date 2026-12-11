# Backtest report: B (long-only)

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

![PnL](pnl.png)

**Robustness of B**

| Variant | PnL € | Sharpe | t | t capped ±200 |
|---|---:|---:|---:|---:|
| fixed threshold 2 €/MWh | +142,359 | 1.82 | 1.62 | 1.71 |
| fixed threshold 5 €/MWh | +116,482 | 1.67 | 1.53 | 1.69 |
| fixed threshold 10 €/MWh | +102,160 | 2.01 | 1.87 | 2.23 |
| B, seeds 5–9 | +141,087 | 2.00 | 1.84 | 2.25 |
| A, seeds 5–9 | +152,649 | 1.77 | 1.70 | 3.31 |

<sub>Engine 1c5cfaf, dataset revision e797a81, code 306b9f7. Every number in [reports/REPORT.md](reports/REPORT.md) and `reports/backtest.json`.</sub>

## Months

| Month | B € | A € | always long € | Engine threshold €/MWh |
|---|---:|---:|---:|---:|
| 2026-01 | -267 | -4,475 | +90,106 | 30 |
| 2026-02 | -991 | -991 | -13,658 | 30 |
| 2026-03 | -1,817 | +10,196 | -25,538 | 20 |
| 2026-04 | -9,716 | -8,548 | -49,881 | 10 |
| 2026-05 | +12,948 | +15,240 | +22,249 | 10 |
| 2026-06 | +28,439 | +35,817 | +30,469 | 5 |
| 2026-07 | +18,699 | +30,832 | +1,952 | 2 |
| 2026-08 | +34,554 | +7,707 | +95,796 | 5 |
| 2026-09 | +60,051 | +66,965 | +47,698 | 2 |
| 2026-10 | +9,632 | -12,607 | +29,425 | 2 |
| 2026-11 | +535 | -2,108 | -3,781 | 30 |
| 2026-12 | +0 | +17,987 | -28,677 | 20 |

## The spread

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

| Hour | Mean | Median | Spikes > +200 | Spikes < −200 |
|---:|---:|---:|---:|---:|
| 0 | +3.7 | -0.3 | 2 | 0 |
| 1 | +4.7 | +1.0 | 3 | 0 |
| 2 | +3.2 | +0.0 | 3 | 0 |
| 3 | +3.8 | +0.4 | 2 | 0 |
| 4 | +2.5 | +0.3 | 0 | 0 |
| 5 | +0.3 | -0.7 | 0 | 0 |
| 6 | -1.3 | -2.6 | 2 | 0 |
| 7 | +1.1 | -2.5 | 13 | 3 |
| 8 | +6.4 | -3.4 | 22 | 5 |
| 9 | +5.4 | +0.1 | 14 | 1 |
| 10 | +11.2 | +1.7 | 28 | 4 |
| 11 | +8.7 | +0.4 | 15 | 3 |
| 12 | +6.8 | +0.6 | 14 | 3 |
| 13 | +4.2 | +0.6 | 8 | 5 |
| 14 | -0.8 | +1.1 | 9 | 5 |
| 15 | -0.9 | -0.6 | 8 | 8 |
| 16 | -5.4 | -3.1 | 5 | 8 |
| 17 | -4.1 | -6.1 | 21 | 11 |
| 18 | -3.6 | -9.1 | 18 | 12 |
| 19 | +0.1 | -10.3 | 40 | 26 |
| 20 | +7.9 | -5.9 | 36 | 8 |
| 21 | +10.5 | -3.1 | 40 | 7 |
| 22 | +8.0 | -1.2 | 15 | 3 |
| 23 | +3.8 | -0.1 | 7 | 0 |

## All figures per leg

```json
{
 "B": {
  "days": 338,
  "days_traded": 236,
  "quarter_hours_traded": 10224,
  "mwh": 25560.0,
  "net_eur": 152066.0,
  "gross_eur": 190406.0,
  "costs_eur": 38340.0,
  "eur_per_mwh": 5.95,
  "hit_rate": 0.466,
  "sharpe_daily_ann": 2.54,
  "t_daily_hac": 2.4,
  "max_drawdown_eur": -31372.0,
  "worst_day_eur": -25713.0,
  "best_day_eur": 23344.0,
  "missing_exit_qh": 0,
  "missing_da_qh": 0,
  "without_best_days_eur": 15856.0,
  "top_qh_net_eur": 56008.0,
  "break_even_slippage_eur_mwh": 6.95,
  "sharpe_first_half": 0.66,
  "sharpe_second_half": 3.86,
  "positive_months": 7,
  "months": 12
 },
 "A": {
  "days": 338,
  "days_traded": 275,
  "quarter_hours_traded": 15462,
  "mwh": 38655.0,
  "net_eur": 156016.0,
  "gross_eur": 213998.0,
  "costs_eur": 57982.0,
  "eur_per_mwh": 4.04,
  "hit_rate": 0.506,
  "sharpe_daily_ann": 2.05,
  "t_daily_hac": 1.99,
  "max_drawdown_eur": -69591.0,
  "worst_day_eur": -30488.0,
  "best_day_eur": 25795.0,
  "missing_exit_qh": 0,
  "missing_da_qh": 0,
  "without_best_days_eur": 5512.0,
  "top_qh_net_eur": 56008.0,
  "break_even_slippage_eur_mwh": 5.04,
  "sharpe_first_half": 1.37,
  "sharpe_second_half": 2.55,
  "positive_months": 7,
  "months": 12
 },
 "A_short": {
  "days": 338,
  "days_traded": 234,
  "quarter_hours_traded": 5238,
  "mwh": 13095.0,
  "net_eur": 3950.0,
  "gross_eur": 23592.0,
  "costs_eur": 19642.0,
  "eur_per_mwh": 0.3,
  "hit_rate": 0.583,
  "sharpe_daily_ann": 0.08,
  "t_daily_hac": 0.07,
  "max_drawdown_eur": -70173.0,
  "worst_day_eur": -30687.0,
  "best_day_eur": 15340.0,
  "missing_exit_qh": 0,
  "missing_da_qh": 0,
  "without_best_days_eur": -69922.0,
  "top_qh_net_eur": 10749.0,
  "break_even_slippage_eur_mwh": 1.3,
  "sharpe_first_half": 1.58,
  "sharpe_second_half": -0.42,
  "positive_months": 7,
  "months": 12
 },
 "always_long": {
  "days": 338,
  "days_traded": 338,
  "quarter_hours_traded": 32448,
  "mwh": 81120.0,
  "net_eur": 196159.0,
  "gross_eur": 317839.0,
  "costs_eur": 121680.0,
  "eur_per_mwh": 2.42,
  "hit_rate": 0.448,
  "sharpe_daily_ann": 1.61,
  "t_daily_hac": 1.3,
  "max_drawdown_eur": -129624.0,
  "worst_day_eur": -48138.0,
  "best_day_eur": 30229.0,
  "missing_exit_qh": 0,
  "missing_da_qh": 0,
  "without_best_days_eur": -26913.0,
  "top_qh_net_eur": 77833.0,
  "break_even_slippage_eur_mwh": 3.42,
  "sharpe_first_half": 0.65,
  "sharpe_second_half": 2.47,
  "positive_months": 7,
  "months": 12
 }
}
```
