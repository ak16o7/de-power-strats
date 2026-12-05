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

![PnL](reports/pnl.png)

**Robustheit von B**

| Variante | PnL € | Sharpe | t | t gekappt ±200 |
|---|---:|---:|---:|---:|
| feste Schwelle 2 €/MWh | +135 781 | 1,77 | 1,57 | 1,61 |
| feste Schwelle 5 €/MWh | +113 630 | 1,66 | 1,51 | 1,65 |
| feste Schwelle 10 €/MWh | +115 480 | 2,23 | 2,05 | 2,38 |
| B, Seeds 5–9 | +146 619 | 2,06 | 1,88 | 2,30 |
| A, Seeds 5–9 | +125 586 | 1,49 | 1,44 | 3,22 |

<sub>Engine 1c5cfaf, Dataset-Revision 8bdf072, Code d3aa9e2. Alle Zahlen in [reports/REPORT.md](reports/REPORT.md) und `reports/backtest.json`.</sub>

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

- **Ablauf:** Täglich um 10:52 startet ein externer Scheduler die GitHub Action über die API
  (11:20 als Reserve, 18:35 für die Abrechnung). Sie übernimmt das Signal, das das Engine
  selbst veröffentlicht hat (`signals/` in de-power-spread), setzt die Shorts auf null und
  committet nach `signals/` (`side` = B, `side_engine` = A). A ist damit Viertelstunde für
  Viertelstunde der Live-Record des Engines. Push-Zeitpunkt und Lauf-Protokoll belegen, dass
  das Signal vor Gate Closure existierte.
- **Ersatz:** Fehlt das Signal des Engines um 11:15 noch, rechnet die Action das Engine selbst,
  mit dessen abgelegtem Monatsmodell, falls vorhanden. Solche Tage stehen im Ledger
  (`engine_source = own_run`) und unten im Live-Block. Bis 30.11.2026 wurde A hier immer selbst
  gerechnet, einige Minuten nach dem Engine und damit teils auf neueren Daten; am 17.11.2026
  wich A deshalb in einer Viertelstunde vom Engine-Record ab (−201 €).
- **Abrechnung:** nach Veröffentlichung des ID-AEP mit der PnL-Funktion des Engines, zusammen
  mit A, A's Shorts, immer long und den gekappten Werten (`live/ledger.csv`).

<!-- LIVE:START -->
47 Tage abgerechnet (2026-10-19 bis 2026-12-04).

| | B: Long-only | A: Engine (Referenz) | A's Shorts | immer long |
|---|---:|---:|---:|---:|
| Netto € | **+11 301** (+4,45 €/MWh) | +25 643 | +14 342 | -10 660 |
| Spread gekappt ±200 €/MWh | +10 796 | +17 780 | | |
| Tage im Plus | 9 von 47 | 14 von 47 | | |

Abbruchgrenze nach 47 Tage (5-%-Quantil des Backtests über gleich lange Zeiträume): -17 561 €, nicht erreicht.
Vorab festgelegte Auswertung nach 120 gezählten Tagen: 47 von 120.

| Liefertag | Signal fertig (UTC) | Long-Viertelstunden | B € | A € | immer long € | B kumuliert € |
|---|---|---:|---:|---:|---:|---:|
| 2026-11-21 | 2026-11-20 09:55 | 0 | +0 | +0 | -988 | +12 096 |
| 2026-11-22 | 2026-11-21 09:55 | 0 | +0 | +0 | -4 116 | +12 096 |
| 2026-11-23 | 2026-11-22 09:55 | 2 | +345 | +345 | -4 997 | +12 441 |
| 2026-11-24 | 2026-11-23 09:55 | 0 | +0 | +0 | +3 835 | +12 441 |
| 2026-11-25 | 2026-11-24 09:55 | 0 | +0 | +0 | -4 065 | +12 441 |
| 2026-11-26 | 2026-11-25 09:54 | 0 | +0 | +0 | -1 282 | +12 441 |
| 2026-11-27 | 2026-11-26 09:54 | 0 | +0 | +0 | -3 089 | +12 441 |
| 2026-11-28 | 2026-11-27 09:54 | 0 | +0 | -1 004 | +7 922 | +12 441 |
| 2026-11-29 | 2026-11-28 09:54 | 0 | +0 | +0 | +2 305 | +12 441 |
| 2026-11-30 | 2026-11-29 09:54 | 0 | +0 | +0 | +4 993 | +12 441 |
| 2026-12-01 | 2026-11-30 09:54 | 1 | +118 | -4 804 | +6 650 | +12 560 |
| 2026-12-02 | 2026-12-01 09:54 | 24 | +2 232 | -249 | +7 158 | +14 792 |
| 2026-12-03 | 2026-12-02 09:54 | 21 | +689 | +17 095 | -14 616 | +15 481 |
| 2026-12-04 | 2026-12-03 09:54 | 33 | -4 180 | +14 036 | -27 869 | +11 301 |

Warten auf ID-AEP: 2026-12-05, 2026-12-06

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
  gestartet: `Live` (Signal 10:52, Reserve 11:20, Abrechnung 18:35), `Backtest` (sonntags 08:00,
  Ergebnisblock im README), `CI`. Optionale Secrets wie beim Engine (`ENTSOE_API_KEY`,
  `NTP_CLIENT_ID`, `NTP_CLIENT_SECRET`).
