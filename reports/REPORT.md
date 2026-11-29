# Backtest-Report: B (Long-only)

Testzeitraum 2026-01-01 bis 2026-11-27 (331 Tage), Walk-Forward des Engines, 10 MW je Viertelstunde, Kosten 1,5 €/MWh Round Trip, Exit ID-AEP. Stand 2026-11-29.

| | **B: Long-only** | A: Engine | immer long |
|---|---:|---:|---:|
| Netto-PnL € | +175 531 | +152 813 | +209 615 |
| Volumen MWh | 25 658 | 39 335 | 79 440 |
| €/MWh | +6,84 | +3,88 | +2,64 |
| Sharpe p. a. (täglich) | 2,81 | 1,99 | 1,80 |
| t (HAC, täglich) | 2,59 | 1,91 | 1,43 |
| Max. Drawdown € | -30 811 | -64 250 | -129 624 |
| Schlechtester Tag € | -26 885 | -30 705 | -48 138 |
| Break-even-Slippage €/MWh | 7,8 | 4,9 | 3,6 |
| Spread gekappt ±200 €/MWh: PnL € (t) | +102 941 (2,72) | +152 364 (3,28) | +15 249 (0,15) |
| Spread gekappt ±100 €/MWh: PnL € (t) | +57 469 (1,74) | +118 995 (3,04) | -82 341 (-0,94) |
| ohne die 10 besten Tage € | +27 304 | -2 430 | -13 456 |
| die 10 besten Viertelstunden € | +60 844 | +60 844 | +77 833 |
| Sharpe 1. / 2. Hälfte | 0,49 / 4,37 | 1,38 / 2,45 | 0,25 / 3,24 |
| Monate im Plus | 7 von 11 | 6 von 11 | 7 von 11 |

- **Zerlegung:** A = B + A's Shorts. Die Shorts allein: -22 718 € auf 13 678 MWh (t -0,42).
- **B gegen A:** +69 €/Tag; bei gleichem Risiko t = 1,09; Sharpe-Differenz +0,82, Block-Bootstrap P(Sharpe B > A) = 0,82, 90-%-Intervall [-0,61; 2,29].
- **B gegen A, Spread gekappt ±200 €/MWh:** bei gleichem Risiko t = -1,07, P(Sharpe B > A) = 0,13.
- **B gegen immer long:** bei gleichem Risiko t = 1,00; P(Sharpe B > immer long) = 0,89, 90-%-Intervall [-0,39; 2,42].

**Lesart**

- Ungekappt hat B die höhere Sharpe (2,81 gegen 1,99), mit gekapptem Spread A (3,48 gegen 2,59). B gewinnt also über die Spike-Flanke, A über die normalen Viertelstunden. Welche Sicht gilt, hängt davon ab, ob die Spike-Preise des ID-AEP tatsächlich erzielbar sind.
- Konzentration: Ohne seine 10 besten Tage bleiben von B +27 304 € (16 % des Gewinns). Das Profil ist rechtsschief: viele kleine Verlusttage, wenige große Gewinntage.
- Die unbedingte Long-Prämie (immer long: Sharpe 1,80, gekappt ±200: +15 249 €) ist fast vollständig Spike-Prämie. B filtert sie mit den Prognosen des Engines: gekappt ±200 bleibt B bei +102 941 €.

![PnL](pnl.png)

**Robustheit von B**

| Variante | PnL € | Sharpe | t | t gekappt ±200 |
|---|---:|---:|---:|---:|
| feste Schwelle 2 €/MWh | +144 235 | 1,89 | 1,67 | 1,77 |
| feste Schwelle 5 €/MWh | +114 028 | 1,67 | 1,52 | 1,68 |
| feste Schwelle 10 €/MWh | +113 165 | 2,18 | 2,00 | 2,27 |
| B, Seeds 5–9 | +144 841 | 2,03 | 1,82 | 2,17 |
| A, Seeds 5–9 | +129 044 | 1,54 | 1,47 | 3,10 |

<sub>Engine 1c5cfaf, Dataset-Revision 53b1edb, Code 3287740. Alle Zahlen in [reports/REPORT.md](reports/REPORT.md) und `reports/backtest.json`.</sub>

## Monate

| Monat | B € | A € | immer long € | Schwelle des Engines €/MWh |
|---|---:|---:|---:|---:|
| 2026-01 | -267 | -4 475 | +90 106 | 30 |
| 2026-02 | -1 134 | -1 134 | -13 658 | 30 |
| 2026-03 | -1 007 | +15 898 | -25 538 | 15 |
| 2026-04 | -9 387 | -9 435 | -49 881 | 10 |
| 2026-05 | +14 535 | +15 966 | +22 249 | 10 |
| 2026-06 | +28 216 | +28 459 | +30 469 | 5 |
| 2026-07 | +20 223 | +33 828 | +1 952 | 5 |
| 2026-08 | +48 571 | +10 725 | +95 796 | 2 |
| 2026-09 | +61 276 | +69 169 | +47 698 | 2 |
| 2026-10 | +14 175 | -5 182 | +29 425 | 2 |
| 2026-11 | +329 | -1 007 | -19 001 | 30 |

## Der Spread

Alle 40 612 Viertelstunden von 2025-10-01 bis 2026-11-28:

| ID-AEP − DA | €/MWh |
|---|---:|
| Mittelwert | +3,33 |
| **Median** | **-1,25** |
| Mittelwert ohne die äußersten 5 % je Seite | -0,33 |
| Mittelwert der Viertelstunden mit \|Spread\| ≤ 100 €/MWh | -1,26 |
| Anteil Viertelstunden mit ID-AEP > DA | 48 % |
| Anteil des obersten 1 % an der Summe aller Spreads | **136 %** |

Spikes über +200 €/MWh: 322 Viertelstunden an 104 Tagen; unter −200 €/MWh: 69. Sie häufen sich in den Rampenstunden (Grafik unten).

| Stunde | Mittelwert | Median | Spikes > +200 | Spikes < −200 |
|---:|---:|---:|---:|---:|
| 0 | +3,6 | -0,3 | 2 | 0 |
| 1 | +4,6 | +0,8 | 3 | 0 |
| 2 | +3,3 | -0,0 | 3 | 0 |
| 3 | +3,8 | +0,4 | 2 | 0 |
| 4 | +2,4 | +0,2 | 0 | 0 |
| 5 | +0,3 | -0,7 | 0 | 0 |
| 6 | -1,8 | -2,9 | 1 | 0 |
| 7 | +0,6 | -2,8 | 11 | 2 |
| 8 | +6,9 | -3,4 | 22 | 1 |
| 9 | +5,6 | +0,1 | 14 | 0 |
| 10 | +11,6 | +1,6 | 28 | 0 |
| 11 | +9,0 | +0,4 | 15 | 3 |
| 12 | +6,6 | +0,5 | 14 | 3 |
| 13 | +3,9 | +0,3 | 8 | 5 |
| 14 | -0,8 | +1,0 | 9 | 4 |
| 15 | -0,5 | -0,7 | 8 | 4 |
| 16 | -4,7 | -3,2 | 5 | 2 |
| 17 | -3,1 | -6,5 | 21 | 3 |
| 18 | -2,3 | -9,3 | 18 | 4 |
| 19 | +0,8 | -10,6 | 40 | 20 |
| 20 | +8,0 | -6,0 | 36 | 8 |
| 21 | +10,7 | -3,1 | 40 | 7 |
| 22 | +7,8 | -1,4 | 15 | 3 |
| 23 | +3,6 | -0,2 | 7 | 0 |

## Alle Kennzahlen je Bein

```json
{
 "B": {
  "days": 331,
  "days_traded": 245,
  "quarter_hours_traded": 10263,
  "mwh": 25657.5,
  "net_eur": 175531.0,
  "gross_eur": 214018.0,
  "costs_eur": 38486.0,
  "eur_per_mwh": 6.84,
  "hit_rate": 0.469,
  "sharpe_daily_ann": 2.81,
  "t_daily_hac": 2.59,
  "max_drawdown_eur": -30811.0,
  "worst_day_eur": -26885.0,
  "best_day_eur": 22533.0,
  "missing_exit_qh": 0,
  "missing_da_qh": 0,
  "without_best_days_eur": 27304.0,
  "top_qh_net_eur": 60844.0,
  "break_even_slippage_eur_mwh": 7.84,
  "sharpe_first_half": 0.49,
  "sharpe_second_half": 4.37,
  "positive_months": 7,
  "months": 11
 },
 "A": {
  "days": 331,
  "days_traded": 276,
  "quarter_hours_traded": 15734,
  "mwh": 39335.0,
  "net_eur": 152813.0,
  "gross_eur": 211816.0,
  "costs_eur": 59002.0,
  "eur_per_mwh": 3.88,
  "hit_rate": 0.505,
  "sharpe_daily_ann": 1.99,
  "t_daily_hac": 1.91,
  "max_drawdown_eur": -64250.0,
  "worst_day_eur": -30705.0,
  "best_day_eur": 25142.0,
  "missing_exit_qh": 0,
  "missing_da_qh": 0,
  "without_best_days_eur": -2430.0,
  "top_qh_net_eur": 60844.0,
  "break_even_slippage_eur_mwh": 4.88,
  "sharpe_first_half": 1.38,
  "sharpe_second_half": 2.45,
  "positive_months": 6,
  "months": 11
 },
 "A_short": {
  "days": 331,
  "days_traded": 234,
  "quarter_hours_traded": 5471,
  "mwh": 13677.5,
  "net_eur": -22718.0,
  "gross_eur": -2202.0,
  "costs_eur": 20516.0,
  "eur_per_mwh": -1.66,
  "hit_rate": 0.573,
  "sharpe_daily_ann": -0.47,
  "t_daily_hac": -0.42,
  "max_drawdown_eur": -64897.0,
  "worst_day_eur": -30615.0,
  "best_day_eur": 13048.0,
  "missing_exit_qh": 0,
  "missing_da_qh": 0,
  "without_best_days_eur": -84131.0,
  "top_qh_net_eur": 10182.0,
  "break_even_slippage_eur_mwh": -0.66,
  "sharpe_first_half": 1.91,
  "sharpe_second_half": -1.4,
  "positive_months": 5,
  "months": 11
 },
 "always_long": {
  "days": 331,
  "days_traded": 331,
  "quarter_hours_traded": 31776,
  "mwh": 79440.0,
  "net_eur": 209615.0,
  "gross_eur": 328775.0,
  "costs_eur": 119160.0,
  "eur_per_mwh": 2.64,
  "hit_rate": 0.444,
  "sharpe_daily_ann": 1.8,
  "t_daily_hac": 1.43,
  "max_drawdown_eur": -129624.0,
  "worst_day_eur": -48138.0,
  "best_day_eur": 30229.0,
  "missing_exit_qh": 0,
  "missing_da_qh": 0,
  "without_best_days_eur": -13456.0,
  "top_qh_net_eur": 77833.0,
  "break_even_slippage_eur_mwh": 3.64,
  "sharpe_first_half": 0.25,
  "sharpe_second_half": 3.24,
  "positive_months": 7,
  "months": 11
 }
}
```
