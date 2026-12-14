# Termin 9 – Dritter Kunde, dieselbe Software Factory

**10:00–15:00 · HarborFlow · HF-V1 · Kundenprojekt 03**

**Lernziele:** L9.1 echte Factory-Wiederverwendung am dritten Kunden; L9.2 CSV+JSONL zu einem fachlich korrekten Vertical Slice integrieren; L9.3 Kundengrenzen und technisch wirksame Qualitätssicherung behalten; L9.4 Aufwand und Risiken des Projektwechsels messen.

## Ablauf und konkrete Aufgaben

**10:00–10:20 — Kundenanfrage klären.** Lest Briefing, Contract und Datenwörterbuch. Schreibt maximal **fünf fachliche Klärungsfragen** in ein Kunden-Issue. Dokumentiert Annahmen ausdrücklich; füllt fehlende Anforderungen nicht heimlich mit eigenen Regeln. Ein Dozent beantwortet Fragen gemäß Lehrer-FAQ, nicht mit individueller Zusatzspezifikation. Erstellt ein `client-03-harborflow`-Repo. Sicherstellen: Nordwerk und HansePack weiterhin gesichert und separat ausführbar.

**10:20–11:00 — Vertical Slice planen.** In einem kurzen ADR: Customer-Konfiguration der bestehenden Factory, Datenwege CSV → Auftragsbestand und JSONL → Ereignisbestand, Uniqueness `(customer_id,id)`, zeitliche Sortierung und Statusabfrage. Keine neue kopierte Factory. Legt Anfangscommit, Tests und Rollenfreigaben fest.

**11:00–12:20 — Einen echten Kunden-Task durch die Factory liefern.** Echte LLM-/Tool-Ausführung unter Ollama oder HAW-ICC mit mindestens zwei strukturiert zusammenarbeitenden Fähigkeiten (beispielsweise Requirements → Backend/QA). Der Agent erzeugt substanziellen, zuordenbaren Produktcode oder einen anwendbaren Patch; ein Mensch prüft. Mindestens einen gültigen Auftrag und ein Ereignis importieren, den Status über die definierte API abrufen. Ein realer Kunden-Task mit Run-ID, Diffs und menschlichem Eingriff wird erwartet; Mock-Tests ersetzen keinen Modellaufruf.

**12:20–12:50 — Pause.**

**12:50–13:55 — Fachlichen Kern nachweisen.** Implementiert die HF-V1-Ausnahmelogik. Testet mindestens: ein `warning`, ein `critical`, ein älteres später importiertes Ereignis und einen fehlerhaften Fremdkunden-Verweis. Prüft den API-Vertrag; die erwarteten Ergebnisse stammen aus `public_expected_HF_V1.json`, nicht aus generierten Agentenausgaben. Ergänzt eine einfache Fehlermeldung. Persistenz-/UI-Vollausbau ist noch nicht Pflicht.

**13:55–14:35 — Projektwechsel und Kosten.** Markiert wiederverwendete Fähigkeiten vs. einmaligen kundenspezifischen Aufwand; notiert bekannte menschliche Stunden nach Art, alle Agentenaufrufe und GitHub-CI (auch fehlgeschlagen). Definiert ein selbst gewähltes Budget für T9–T12, keine versteckte Schwelle.

**14:35–15:00 — Repo-Freeze.** `evidence/session-09.md` verlinkt Factory-Commit, Produkt-Commit, Issue, mindestens einen echten Run, Daten-/Contract-Tests, personengebundenen Review, Kosten, Risikoliste und höchstens drei nächste Schritte.

**Heute nicht erforderlich:** Vollständige Browseroberfläche, sämtliche ungültigen Fälle, Human-Decision-Audit oder produktives Deployment. Auch kein neuer Agent allein der Anzahl wegen.
