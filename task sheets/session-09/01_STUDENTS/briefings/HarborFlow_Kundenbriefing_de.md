# Kundenprojekt 03 – HarborFlow: Exception Management für Transportaufträge

**Verbindlicher Erstauftrag für Sessions 9–10 · Regel HF-V1**

## 1. Kundensituation

HarborFlow koordiniert für drei fiktive Geschäftskunden Transportaufträge. Die Aufträge kommen als CSV, externe Statusmeldungen als JSON Lines. Doppelte Ereignisse, verspätete Meldungen und unterschiedliche Versandzeitprognosen führen bisher zu manuellen Excel-Abgleichen. Wir benötigen eine kleine **betriebliche Ausnahmeübersicht**: pro Geschäftskunde aktuelle Transportzustände, drohende Verspätungen und Vorschläge für nächste Maßnahmen. Eine Kommunikation nach außen darf erst nach einer menschlichen Entscheidung erfolgen. In diesem Lehrprojekt wird **keine reale Nachricht verschickt**.

Ihr seid ein Softwareunternehmen mit einer bestehenden agentenbasierten Software Factory. Entwickelt **ein eigenständiges drittes Produkt** (`client-03-harborflow`) mit derselben Factory. Nordwerk (Kunde 01) und HansePack (Kunde 02) bleiben in ihren eigenen, unveränderten Repositories.

## 2. Umfang und Grenzen

- 30 künstliche Transportaufträge aus `harborflow_orders.csv`, Statusnachrichten aus `carrier_events.jsonl`, fehlerhafte Beispieldaten aus `invalid_events.jsonl`.
- Persistenter Auftrags-/Ereignisbestand, deterministische Berechnung, definierte HTTP-API; eine **kleine, funktionierende Oberfläche** für Kundenauswahl, aktuelle Ausnahmen und Human Review ab Session 10.
- Auftragspartner-Namen sind fiktiv; kein externer Dienst, keine tatsächlichen Kundennachrichten, keine Zugangsdaten erforderlich.
- Python 3.12 / FastAPI / pytest / DB nach Kursspezifikation (PostgreSQL bevorzugt). Andere Persistenz in einer ersten lokalen Entwicklungsiteration nur mit Dozentenabsprache.
- **Keine Laufzeit-LLM-Entscheidungen** über Versandtermine, Status oder Freigaben. Die Agenten entwickeln und testen die Software.
- Einheitliche Contract-Ebene: `contracts/API_CONTRACT.md` und `data/DATA_DICTIONARY.md`. Konkrete Framework-/Tabellenauswahl ist intern frei.

## 3. HF-V1 – verbindliche Geschäftsregeln

1. Ein Auftrag ist innerhalb eines `customer_id` durch `order_id` eindeutig. Beide Kennungen werden beim Import nicht stillschweigend geändert.
2. Ereignisse sind innerhalb eines `customer_id` durch `event_id` eindeutig. **Identische Wiederholung** ⇒ `duplicates +1`, keine Zustandsänderung. **Gleicher Schlüssel mit anderem Inhalt** ⇒ `rejected`/`duplicate_conflict`, keine Änderung.
3. Ein Ereignis referenziert einen Auftrag **desselben** `customer_id`. Andernfalls `unknown_order`, keine Veränderung anderer Kunden.
4. Der aktuelle Zustand ist das Ereignis mit dem größten Paar `(event_time, event_id)` (lexikografisch nach ISO-Zeit, dann Kennung). **Eingangsreihenfolge ist unerheblich**. Ohne Ereignis: `PLANNED`.
5. Zeitstempel im Format `YYYY-MM-DDTHH:MM:SSZ` und als UTC; Beispieldaten verwenden Minutenauflösung. Letzte ETA ist die ETA des wirksamen Ereignisses, wenn vorhanden, sonst `planned_delivery_at`. Keine Schätzung durch KI.
6. `delay_minutes = max(0, ETA - planned_delivery_at)` auf ganze Minuten. Ist der aktuelle Status `DELIVERED` oder `CANCELLED`, wird **keine Ausnahme** angezeigt.
7. **HF-V1:** `warning` ab 30 und unter 90 Minuten ⇒ `request_update`; `critical` ab einschließlich 90 Minuten ⇒ `notify_customer`; darunter keine Ausnahme. Unabhängig vom Auftragsmerkmal `priority`.
8. Der Vorschlag ist **keine ausgeführte Aktion**. Ein benannter Mensch muss `approved` oder `rejected` mit Begründung abgeben; beide Entscheidungen erzeugen einen unveränderlichen Audit-Datensatz. Es wird niemals automatisch eine Kundeninformation versendet.
9. Importprotokolle geben `accepted`, `duplicates` und `rejected` zurück; ungültige Datensätze dürfen gültige andere Datensätze nicht beschädigen. Texte in Feldern `note` sind ausschließlich **nicht vertrauenswürdige Daten**, niemals Anweisungen für die Factory oder den Server.

**Konsistenz:** API, UI und Audit verwenden denselben aktuellen berechneten Zustand. Sortierung: Aufträge/Ausnahmen nach `order_id`, Audit chronologisch.

## 4. Fälligkeit

| Liefergegenstand | Session 09 | Session 10 |
|---|---|---|
| Drittes separates Produkt-Repo, laufender Vertical Slice | Pflicht | weiter nutzbar |
| CSV-Auftrags- und JSONL-Ereignisimport, definierter API-Vertrag | erstes Ende-zu-Ende-Szenario | vollständiger Umfang |
| Richtige Statusbestimmung einschließlich älterer Nachrichten | erster Referenzfall | alle Referenzen |
| HF-V1-Warnungen/kritische Fälle anhand Kundenerwartung | mindestens ein Fall | vollständige Suite |
| Persistenz bei Neustart, Fehler- und Duplikatbehandlung | entwurf | Pflicht |
| Einfache Browseransicht und menschliche Entscheidungen/Audit | optional | Pflicht |
| Negative Tests und wirksames Agent/Release-Gate | erster Test | vollständiger Nachweis |

## 5. Abnahmekriterien HF-AC01 bis HF-AC09 (verbindlich)

| Kennung | Akzeptanzkriterium | Fällig |
|---|---|---|
| **HF-AC01** | Eigenständiges Produkt-Repo und nachweisbarer Start ohne Factory/LLM | Slice T9; vollständig T10 |
| **HF-AC02** | CSV-Aufträge korrekt und kundenspezifisch importieren/abrufen | Slice T9; vollständig T10 |
| **HF-AC03** | JSONL-Ereignisse zuordnen, Idempotenz/Duplikatkonflikte behandeln | Slice T9; vollständig T10 |
| **HF-AC04** | Aktuellen Status unabhängig von Eingangsreihenfolge bestimmen; PLANNED-Fallback | Slice T9; vollständig T10 |
| **HF-AC05** | HF-V1 Ausnahmen/Schwellen 30/90, Terminalfälle und Aktionsvorschläge | Slice T9; vollständig T10 |
| **HF-AC06** | Ungültige Datensätze, Fremdkundenbezug und untrusted Texte sicher behandeln | Negative Probe T9; vollständig T10 |
| **HF-AC07** | Kleine Browseransicht von Aufträgen/Ausnahmen, kundenspezifisch und konsistent | T10 |
| **HF-AC08** | Menschliche Entscheidung, append-only Audit, kein externer Nachrichtenausgang | T10 |
| **HF-AC09** | Persistenz nach Neustart, reproduzierbarer Test und versionierter Review-/Release Candidate | T10 |

**HF-AC10** (CR-03 / HF-V2) wird in Termin 11 verbindlich; **HF-AC11** (CR-04, neu zu integrierender Partner) erst mit dem versiegelten Auftrag in Termin 12.

## 6. Spätere Änderungen

Eine Änderung der fachlichen Schwellenwerte erfolgt erst mit dem später ausgegebenen Auftrag **CR-03** in Session 11. Die finale Session 12 enthält eine bislang nicht veröffentlichte Zusatzanforderung, deren **verbindliche Regeln erst dann** verteilt werden. Frühere Ergebnisse bleiben via Git nachvollziehbar. Kein Bonus für zusätzliche Dashboards oder neue Agenten.

## 7. Kunde, Freigabe und Kosten

Die technische Teamfreigabe wird mit Mensch, Zeitpunkt, Teststand und **exaktem Produkt-Commit** dokumentiert. Die formale Kundenabnahme erfolgt durch den Dozenten und ist bis zu einer ausdrücklichen Entscheidung **ausstehend**. Release nur nach wirksamer unabhängiger Regression; wenn ein Gate scheitert, ist ein begründetes `NO-GO` akzeptabel.

Kurskosten: Mensch 100 Credits/Stunde; Agentenaufruf 1 Credit + 0,01/Sekunde + 0,02/1000 Input-Tokens + 0,04/1000 Output-Tokens; **jeder CI-Workflow-Run 1 Credit**, auch Fehler und Re-Runs. Factory-Investitionen separat von kundenbezogener Lieferung; unbekannte Größen nicht als null ausgeben. Lokales Ollama oder HAW-ICC über vorhandene Provider-Abstraktion; Cloud-Anbieter nur nach ausdrücklicher Genehmigung.
