# Backtest-Report: B (Long-only)

Testzeitraum 2026-01-01 bis 2026-11-29 (333 Tage), Walk-Forward des Engines, 10 MW je Viertelstunde, Kosten 1,5 €/MWh Round Trip, Exit ID-AEP. Stand 2026-12-01.

| | **B: Long-only** | A: Engine | immer long |
|---|---:|---:|---:|
| Netto-PnL € | +168 189 | +144 647 | +219 843 |
| Volumen MWh | 26 128 | 39 812 | 79 920 |
| €/MWh | +6,44 | +3,63 | +2,75 |
| Sharpe p. a. (täglich) | 2,68 | 1,88 | 1,88 |
| t (HAC, täglich) | 2,49 | 1,79 | 1,50 |
| Max. Drawdown € | -32 109 | -70 120 | -129 624 |
| Schlechtester Tag € | -26 885 | -31 002 | -48 138 |
| Break-even-Slippage €/MWh | 7,4 | 4,6 | 3,8 |
| Spread gekappt ±200 €/MWh: PnL € (t) | +94 252 (2,54) | +135 618 (2,91) | +25 476 (0,25) |
| Spread gekappt ±100 €/MWh: PnL € (t) | +49 086 (1,51) | +102 468 (2,62) | -73 228 (-0,84) |
| ohne die 10 besten Tage € | +20 460 | -11 000 | -3 229 |
| die 10 besten Viertelstunden € | +60 844 | +60 844 | +77 833 |
| Sharpe 1. / 2. Hälfte | 0,67 / 4,05 | 1,40 / 2,27 | 0,39 / 3,27 |
| Monate im Plus | 7 von 11 | 6 von 11 | 7 von 11 |

- **Zerlegung:** A = B + A's Shorts. Die Shorts allein: -23 542 € auf 13 685 MWh (t -0,44).
- **B gegen A:** +71 €/Tag; bei gleichem Risiko t = 1,07; Sharpe-Differenz +0,80, Block-Bootstrap P(Sharpe B > A) = 0,80, 90-%-Intervall [-0,62; 2,21].
- **B gegen A, Spread gekappt ±200 €/MWh:** bei gleichem Risiko t = -0,88, P(Sharpe B > A) = 0,17.
- **B gegen immer long:** bei gleichem Risiko t = 0,79; P(Sharpe B > immer long) = 0,82, 90-%-Intervall [-0,61; 2,24].

**Lesart**

- Ungekappt hat B die höhere Sharpe (2,68 gegen 1,88), mit gekapptem Spread A (3,09 gegen 2,37). B gewinnt also über die Spike-Flanke, A über die normalen Viertelstunden. Welche Sicht gilt, hängt davon ab, ob die Spike-Preise des ID-AEP tatsächlich erzielbar sind.
- Konzentration: Ohne seine 10 besten Tage bleiben von B +20 460 € (12 % des Gewinns). Das Profil ist rechtsschief: viele kleine Verlusttage, wenige große Gewinntage.
- Die unbedingte Long-Prämie (immer long: Sharpe 1,88, gekappt ±200: +25 476 €) ist fast vollständig Spike-Prämie. B filtert sie mit den Prognosen des Engines: gekappt ±200 bleibt B bei +94 252 €.

![PnL](pnl.png)

**Robustheit von B**

| Variante | PnL € | Sharpe | t | t gekappt ±200 |
|---|---:|---:|---:|---:|
| feste Schwelle 2 €/MWh | +135 781 | 1,77 | 1,57 | 1,61 |
| feste Schwelle 5 €/MWh | +113 630 | 1,66 | 1,51 | 1,65 |
| feste Schwelle 10 €/MWh | +115 480 | 2,23 | 2,05 | 2,38 |
| B, Seeds 5–9 | +146 619 | 2,06 | 1,88 | 2,30 |
| A, Seeds 5–9 | +125 586 | 1,49 | 1,44 | 3,22 |

<sub>Engine 1c5cfaf, Dataset-Revision 8bdf072, Code d3aa9e2. Alle Zahlen in [reports/REPORT.md](reports/REPORT.md) und `reports/backtest.json`.</sub>

## Monate

| Monat | B € | A € | immer long € | Schwelle des Engines €/MWh |
|---|---:|---:|---:|---:|
| 2026-01 | -267 | -4 475 | +90 106 | 30 |
| 2026-02 | -994 | -994 | -13 658 | 30 |
| 2026-03 | -2 550 | +8 403 | -25 538 | 20 |
| 2026-04 | -9 712 | -9 769 | -49 881 | 10 |
| 2026-05 | +14 311 | +18 387 | +22 249 | 10 |
| 2026-06 | +28 716 | +35 530 | +30 469 | 5 |
| 2026-07 | +18 956 | +32 871 | +1 952 | 2 |
| 2026-08 | +48 586 | +11 654 | +95 796 | 2 |
| 2026-09 | +60 594 | +68 200 | +47 698 | 2 |
| 2026-10 | +10 120 | -12 685 | +29 425 | 2 |
| 2026-11 | +429 | -2 476 | -8 774 | 30 |

## Der Spread

Alle 40 804 Viertelstunden von 2025-10-01 bis 2026-11-30:

| ID-AEP − DA | €/MWh |
|---|---:|
| Mittelwert | +3,42 |
| **Median** | **-1,20** |
| Mittelwert ohne die äußersten 5 % je Seite | -0,24 |
| Mittelwert der Viertelstunden mit \|Spread\| ≤ 100 €/MWh | -1,18 |
| Anteil Viertelstunden mit ID-AEP > DA | 48 % |
| Anteil des obersten 1 % an der Summe aller Spreads | **132 %** |

Spikes über +200 €/MWh: 322 Viertelstunden an 104 Tagen; unter −200 €/MWh: 69. Sie häufen sich in den Rampenstunden (Grafik unten).

| Stunde | Mittelwert | Median | Spikes > +200 | Spikes < −200 |
|---:|---:|---:|---:|---:|
| 0 | +3,6 | -0,4 | 2 | 0 |
| 1 | +4,7 | +0,8 | 3 | 0 |
| 2 | +3,2 | -0,0 | 3 | 0 |
| 3 | +3,8 | +0,4 | 2 | 0 |
| 4 | +2,4 | +0,2 | 0 | 0 |
| 5 | +0,3 | -0,7 | 0 | 0 |
| 6 | -1,8 | -2,9 | 1 | 0 |
| 7 | +0,8 | -2,7 | 11 | 2 |
| 8 | +7,1 | -3,4 | 22 | 1 |
| 9 | +6,0 | +0,1 | 14 | 0 |
| 10 | +11,7 | +1,7 | 28 | 0 |
| 11 | +9,1 | +0,4 | 15 | 3 |
| 12 | +6,7 | +0,6 | 14 | 3 |
| 13 | +4,1 | +0,5 | 8 | 5 |
| 14 | -0,7 | +1,0 | 9 | 4 |
| 15 | -0,3 | -0,7 | 8 | 4 |
| 16 | -4,4 | -3,1 | 5 | 2 |
| 17 | -2,9 | -6,3 | 21 | 3 |
| 18 | -2,2 | -9,1 | 18 | 4 |
| 19 | +1,0 | -10,4 | 40 | 20 |
| 20 | +8,0 | -6,0 | 36 | 8 |
| 21 | +10,6 | -3,2 | 40 | 7 |
| 22 | +7,8 | -1,4 | 15 | 3 |
| 23 | +3,6 | -0,2 | 7 | 0 |

## Alle Kennzahlen je Bein

```json
{
 "B": {
  "days": 333,
  "days_traded": 238,
  "quarter_hours_traded": 10451,
  "mwh": 26127.5,
  "net_eur": 168189.0,
  "gross_eur": 207380.0,
  "costs_eur": 39191.0,
  "eur_per_mwh": 6.44,
  "hit_rate": 0.466,
  "sharpe_daily_ann": 2.68,
  "t_daily_hac": 2.49,
  "max_drawdown_eur": -32109.0,
  "worst_day_eur": -26885.0,
  "best_day_eur": 22750.0,
  "missing_exit_qh": 0,
  "missing_da_qh": 0,
  "without_best_days_eur": 20460.0,
  "top_qh_net_eur": 60844.0,
  "break_even_slippage_eur_mwh": 7.44,
  "sharpe_first_half": 0.67,
  "sharpe_second_half": 4.05,
  "positive_months": 7,
  "months": 11
 },
 "A": {
  "days": 333,
  "days_traded": 276,
  "quarter_hours_traded": 15925,
  "mwh": 39812.5,
  "net_eur": 144647.0,
  "gross_eur": 204365.0,
  "costs_eur": 59719.0,
  "eur_per_mwh": 3.63,
  "hit_rate": 0.501,
  "sharpe_daily_ann": 1.88,
  "t_daily_hac": 1.79,
  "max_drawdown_eur": -70120.0,
  "worst_day_eur": -31002.0,
  "best_day_eur": 25510.0,
  "missing_exit_qh": 0,
  "missing_da_qh": 0,
  "without_best_days_eur": -11000.0,
  "top_qh_net_eur": 60844.0,
  "break_even_slippage_eur_mwh": 4.63,
  "sharpe_first_half": 1.4,
  "sharpe_second_half": 2.27,
  "positive_months": 6,
  "months": 11
 },
 "A_short": {
  "days": 333,
  "days_traded": 237,
  "quarter_hours_traded": 5474,
  "mwh": 13685.0,
  "net_eur": -23542.0,
  "gross_eur": -3015.0,
  "costs_eur": 20528.0,
  "eur_per_mwh": -1.72,
  "hit_rate": 0.566,
  "sharpe_daily_ann": -0.49,
  "t_daily_hac": -0.44,
  "max_drawdown_eur": -70005.0,
  "worst_day_eur": -30615.0,
  "best_day_eur": 13048.0,
  "missing_exit_qh": 0,
  "missing_da_qh": 0,
  "without_best_days_eur": -84149.0,
  "top_qh_net_eur": 10182.0,
  "break_even_slippage_eur_mwh": -0.72,
  "sharpe_first_half": 1.79,
  "sharpe_second_half": -1.31,
  "positive_months": 5,
  "months": 11
 },
 "always_long": {
  "days": 333,
  "days_traded": 333,
  "quarter_hours_traded": 31968,
  "mwh": 79920.0,
  "net_eur": 219843.0,
  "gross_eur": 339723.0,
  "costs_eur": 119880.0,
  "eur_per_mwh": 2.75,
  "hit_rate": 0.446,
  "sharpe_daily_ann": 1.88,
  "t_daily_hac": 1.5,
  "max_drawdown_eur": -129624.0,
  "worst_day_eur": -48138.0,
  "best_day_eur": 30229.0,
  "missing_exit_qh": 0,
  "missing_da_qh": 0,
  "without_best_days_eur": -3229.0,
  "top_qh_net_eur": 77833.0,
  "break_even_slippage_eur_mwh": 3.75,
  "sharpe_first_half": 0.39,
  "sharpe_second_half": 3.27,
  "positive_months": 7,
  "months": 11
 }
}
```
