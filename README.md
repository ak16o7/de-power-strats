# de-power-strats

Handelsstrategien auf dem Spread-Modell von
[de-power-spread](https://github.com/ak16o7/de-power-spread) (im Folgenden: Engine).
Dieses Repo enthält **Strategie B, Long-only**: die Positionen des Engines unverändert,
jede Short-Position auf null. Backtest über den Walk-Forward des Engines, seit Oktober 2026
live mit öffentlichem, zeitgestempeltem Signal vor jeder Auktion.

Die Begründung ist eine Eigenschaft des Spreads, keine Verbesserung des Modells. Der ID-AEP
misst die letzten 500 MW vor Handelsschluss; dort entstehen Knappheitsspitzen fast nur nach
oben. Eine Short-Position verkauft diese Spitzen, ohne dafür eine Prämie zu bekommen, denn
die Prognose des Engines bildet die Spike-Flanke nicht ab.

## Hypothese

Der Spread ID-AEP − DA ist in der typischen Viertelstunde leicht negativ und im Mittel
positiv. Der Mittelwert stammt aus einem sehr kleinen Teil der Viertelstunden:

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

- **Mechanik:** In den Rampenstunden (Morgen, Abend) trifft knappe flexible Leistung auf den
  dünnsten Teil des Intraday-Handels kurz vor Gate Closure. Der ID-AEP bildet genau diesen
  Teil ab. Abwärtsspitzen gibt es auch (Solarüberschuss mittags), aber deutlich seltener und
  kleiner.
- **Was das für Shorts heißt:** Das Engine schätzt den Erwartungswert auf einem
  winsorisierten Ziel (1 %/99 %). Eine Short-Position mit wenigen €/MWh prognostiziertem Edge
  trägt deshalb ein Aufwärtsrisiko, das in der Prognose nicht enthalten ist und mit fester
  Größe von 10 MW voll durchschlägt.
- **Was B ist:** dieselbe Prognose, ein anderes Risikoprofil. Rechtsschief, viele kleine
  Verlusttage, wenige große Gewinntage. B ist keine bessere Prognose und kein Beleg für einen
  Edge; die Zahlen unten zeigen, wo B gewinnt und wo nicht.

## Definition

| | |
|---|---|
| Entscheidung | 11:00 Uhr D-1, vor der Day-Ahead-Auktion (SDAC, Gate Closure 12:00) |
| Position je Viertelstunde | B = max(A, 0), mit A ∈ {−1, 0, +1} × 10 MW aus dem Engine |
| Einstieg / Ausstieg | Day-Ahead-Preis / ID-AEP (Benchmark, nicht handelbar) |
| Kosten | 0,25 €/MWh je Leg + 1,0 €/MWh Slippage = 1,5 €/MWh Round Trip |
| Modell, Features, Schwelle | unverändert aus dem Engine (Submodul `engine`, fester Commit): Gradient Boosting, Mittel aus 5 Fits, monatlicher Walk-Forward, Schwelle monatlich auf 28 Validierungstagen gewählt |

Die Schwelle wählt das Engine für A; B übernimmt sie, ohne sie für sich neu zu optimieren.
Auf den Ergebnissen von B ist nichts gefittet. Die PnL-Funktion, der Verfügbarkeitsfilter
und der Data Guard sind die des Engines.

## Ergebnis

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

Zerlegung: A = B + A's Shorts. „Immer long“ misst die unbedingte Long-Prämie des Spreads;
die gekappten Werte zeigen das Ergebnis ohne die Spike-Flanke.

## Einordnung und Grenzen

- **Kein Out-of-sample-Beleg.** Die Regel wurde nach der Analyse des Backtests von A
  festgelegt. Der Backtest von B zeigt, was die Regel auf diesen Daten getan hätte, beweist
  aber nichts. Belastbar ist erst der Live-Track-Record unten.
- **Abhängig von der Spike-Flanke.** Im Backtest bis Oktober 2026 war B ungekappt besser als
  A, mit gekapptem Spread nicht (Lesart oben). Ob die Spike-Preise des ID-AEP erzielbar sind, ist offen: Der Index ist nicht handelbar und
  misst die letzten 500 MW. Eine reale Ausführung über die letzten Handelsstunden (ID1/ID3)
  würde einen Teil davon nicht einfangen.
- **Konzentriert und regimeabhängig.** Ein großer Teil des PnL stammt aus wenigen Tagen. Die
  Long-Prämie war nicht in allen Monaten da; mehr Flexibilität im System (Batterien) kann
  Knappheitsspitzen dämpfen.
- **Nicht signifikant gegen A.** Im Backtest bis Oktober 2026 lag der gepaarte Vergleich gegen A
  unter t = 2.
- **Datenstand.** Die Wetterhistorie des Engines wird laufend um vollständige Modellläufe
  ergänzt, derzeit für November 2025 bis Mai 2026. Jede Ergänzung ändert die Features dieser
  Monate und damit die Backtest-Zahlen von A und B; jede Zahl trägt die Dataset-Revision
  (Fußzeile unter dem Ergebnis).
- Wie beim Engine: Signal, kein Handelssystem; kein Portfoliokontext, keine Intraday-Auktionen.

## Vorab festgelegte Live-Auswertung

Festgelegt vor dem ersten Live-Signal von B (Commit-Zeitpunkt dieses Abschnitts), danach
nicht geändert; die Werte stehen in [`strats/config.py`](strats/config.py).

- **Start:** das erste Signal nach diesem Commit. Gezählt wird jeder Liefertag, dessen Signal
  vor 11:50 Uhr fertig war; Tage ohne Signal werden aufgeführt, nicht nachgerechnet.
- **Auswertung nach 120 gezählten Tagen.** B ersetzt A nur, wenn B gegen A bei gleichem Risiko
  t > 1 erreicht, ungekappt **und** mit bei ±200 €/MWh gekapptem Spread, und der maximale
  Drawdown von B nicht schlechter ist als der von A. Sonst bleibt A.
- **Abbruch:** Fällt der kumulierte Live-PnL von B unter das 5-%-Quantil der Backtest-Summen
  über gleich viele Tage, wird B eingestellt.

## Live-Track-Record

- **Ablauf:** Täglich um 11:22 startet ein externer Scheduler die GitHub Action über die API
  (11:37 als Reserve, 18:35 für die Abrechnung). Das Engine veröffentlicht sein Signal seit dem
  08.12.2026 erst gegen 11:17 (Lauf um 11:15, Reserve 11:30), damit es dieselben Daten wie
  sein Backtest sieht. Sie übernimmt das Signal, das das Engine
  selbst veröffentlicht hat (`signals/` in de-power-spread), setzt die Shorts auf null und
  committet nach `signals/` (`side` = B, `side_engine` = A). A ist damit Viertelstunde für
  Viertelstunde der Live-Record des Engines. Push-Zeitpunkt und Lauf-Protokoll belegen, dass
  das Signal vor Gate Closure existierte.
- **Ersatz:** Fehlt das Signal des Engines um 11:35 noch, rechnet die Action das Engine selbst,
  mit dessen abgelegtem Monatsmodell, falls vorhanden. Solche Tage stehen im Ledger
  (`engine_source = own_run`) und unten im Live-Block. Bis 30.11.2026 wurde A hier immer selbst
  gerechnet, einige Minuten nach dem Engine und damit teils auf neueren Daten; am 17.11.2026
  wich A deshalb in einer Viertelstunde vom Engine-Record ab (−201 €).
- **Abrechnung:** nach Veröffentlichung des ID-AEP mit der PnL-Funktion des Engines, zusammen
  mit A, A's Shorts, immer long und den gekappten Werten (`live/ledger.csv`).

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

## Reproduktion

```bash
git clone --recursive https://github.com/ak16o7/de-power-strats
cd de-power-strats
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt

python -m pytest                       # synthetische Daten, kein Netz
python -m strats fetch --full          # Daten seit 2025-10-01 (ohne API-Keys über freie Quellen)
python -m strats backtest --robustness # Engine-Walk-Forward, B und Zerlegung -> reports/, README
```

- **Code:** `strats/rule.py` (die Regel, zwei Zeilen), `strats/analysis.py` (Backtest und
  Zerlegung), `strats/live.py` (Signal, Abrechnung, Auswertung), `strats/report.py`.
- **Engine:** Submodul `engine` auf festem Commit. Ein Update des Engines ändert die
  Prognosen und wird als eigener Commit mit neuem Backtest dokumentiert.
- **Betrieb:** Workflows in `.github/workflows`, von außen per `workflow_dispatch`-API
  gestartet: `Live` (Signal 11:22, Reserve 11:37, Abrechnung 18:35), `Backtest` (sonntags 08:00,
  Ergebnisblock im README), `CI`. Optionale Secrets wie beim Engine (`ENTSOE_API_KEY`,
  `NTP_CLIENT_ID`, `NTP_CLIENT_SECRET`).
