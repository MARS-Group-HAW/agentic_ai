# Bewertungsraster Termin 9 – Software Factory / HarborFlow

**Unbenotetes Projekt · Formatives Feedback · 100 Punkte · Version 1.0**

Gleicher Bewertungsgrundsatz wie Termine 6–8: Nur nachgewiesene studentische Leistung gegenüber dem Starter; reale Traces dürfen einen Live-Neulauf ersetzen, Mock-Tests keinen realen LLM-Lauf belegen. Nur **10/5/0** für 10-Punkte-Kriterien, **5/3/0** für 5-Punkte-Kriterien. „Teilweise“ verlangt einen sinnvollen belegten Kern und konkrete Lücke. Unbekannte Evidenz als unbekannt kennzeichnen; keine versteckten Abzüge/Caps. Keine Vorwegnahme späterer Anforderungen. Kritische committed secrets gesondert markieren. Echte Reviews, UI und Governance werden menschlich beurteilt.

**Tagesziel vollständig erreicht** nur mit **mindestens 70/100**, **A ≥ 28/40**, **C ≥ 10/20** und **allen vier Lernzielen erreicht**. Andernfalls bei Teilfortschritt *teilweise*, sonst *nicht erreicht*; entscheidende unbekannte Evidenz = *offen*.

## Einzelkriterien / Criteria

| ID | Max | Vollständiger Nachweis | Belege |
|---|---:|---|---|
| A1 | 10 | Zentraler bestehender Factory-Workflow wechselt über Projektkonfiguration zu Kunde 03; beide früheren Produkte getrennt. | Factory-Commit, Task, Trace, Code/Test |
| A2 | 10 | Realer LLM-/Tool-Lauf mit zwei strukturiert kooperierenden Fähigkeiten, substanzieller Produktdiff und dokumentierte menschliche Intervention. | Factory-Commit, Task, Trace, Code/Test |
| A3 | 10 | Nachweisbare Kundenscope-Regeln und negative Fremdkundenprobe; Agenten-Schreibbereich auf Produkt 03 beschränkt. | Factory-Commit, Task, Trace, Code/Test |
| A4 | 10 | Neuer Kunden-Task besitzt unabhängige fachliche Tests und technisches Gate; Fehlerzustand verhindert Freigabe. | Factory-Commit, Task, Trace, Code/Test |
| B1 | 5 | CSV-Auftrag nach Vertrag importiert und per API abrufbar. | Produkt-Code, Referenz, API/UI, pytest |
| B2 | 5 | JSONL-Ereignis importiert, richtig dem kundenbezogenen Auftrag zugeordnet. | Produkt-Code, Referenz, API/UI, pytest |
| B3 | 5 | Status nach Ereigniszeit, nicht Importreihenfolge; PLANNED-Fallback richtig. | Produkt-Code, Referenz, API/UI, pytest |
| B4 | 5 | HF-V1 warning/critical korrekt, einschl. Grenzfall und Terminalstatus. | Produkt-Code, Referenz, API/UI, pytest |
| B5 | 5 | Integrierter Vertical Slice als nachvollziehbarer API-Ablauf inklusive Fehlerfall. | Produkt-Code, Referenz, API/UI, pytest |
| B6 | 5 | Separates Produkt-Repo mit unveränderten Daten und unabhängig ausführbarem Test-/Startweg. | Produkt-Code, Referenz, API/UI, pytest |
| C1 | 5 | Projektwechsel-Messung mit Eingabe-/Ausgangscommit, menschlicher Zeit und tatsächlichen Iterationen. | Rohdaten, Ledger, Experiment, Vergleich |
| C2 | 5 | Tageskosten inkl. aller Agenten-/CI-Läufe und realer menschlicher Tätigkeit; unbekannte Größen ausgewiesen. | Rohdaten, Ledger, Experiment, Vergleich |
| C3 | 5 | Belege für wirklich wiederverwendete Fähigkeiten vs. HarborFlow-spezifische Anpassung. | Rohdaten, Ledger, Experiment, Vergleich |
| C4 | 5 | Begründetes T9–T12-Budget und Engpass-/Risikoanalyse, keine Euro-Rentabilitätsbehauptung. | Rohdaten, Ledger, Experiment, Vergleich |
| D1 | 5 | Kundenfragen, Annahmen und benannter Review mit konkretem Ergebnis dokumentiert. | Freigabe, Hand-off, Session-Index |
| D2 | 5 | `evidence/session-09.md` verbindet tatsächliche Factory-/Produkt-Commits, Test, Run, Kosten und nächsten Schritt. | Freigabe, Hand-off, Session-Index |

## Lernziele (gesondert nachweisen)

| Ziel | Erforderliche Einzelwerte | Zusatzbedingung |
|---|---|---|
| L9.1 | A1 = 10; A2 = 10 | Echte Wiederverwendung / genuine reuse |
| L9.2 | B1 = 5; B2 = 5; B3 ≥ 3 | Integrierter Vertical Slice / integrated vertical slice |
| L9.3 | A3 ≥ 5; A4 ≥ 5 | Begrenzte Rechte, Gate / scope and gate |
| L9.4 | C1 ≥ 3; C2 ≥ 3; C3 ≥ 3; D2 ≥ 3 | Belegter Projektwechsel / evidenced project switch |

**A Factory 40 · B Kundenprodukt 30 · C Messung & Lernen 20 · D Verantwortung 10 = 100.**

## Bewertungsprotokoll

Team, Session, genaue Factory-/Produkt-Commit-IDs und Freeze-Zeit; jedes der 16 Kriterien mit Punkten und beobachtetem Beleg; Teilsummen, vier Lernzielstatus (`erreicht/teilweise/nicht erreicht/unbekannt`), Tagesziel, max. 3 priorisierte nächste Schritte. **Ein sicher begründetes No-Go kann in D1 und B6 gemäß Kriterien punkten, aber ersetzt keinen funktionalen Nachweis B1–B5.**
