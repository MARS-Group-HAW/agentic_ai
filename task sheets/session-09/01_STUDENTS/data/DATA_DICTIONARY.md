# HarborFlow data dictionary · DE/EN

All rows are **synthetic**. UTC timestamps use `YYYY-MM-DDTHH:MM:SSZ` with exact seconds; sample timestamps are minute-aligned. Parse as UTC; do not use server local time. No live clocks or external arrival events affect evaluation.

| File | Format | Content | Requirement |
|---|---|---|---|
| `harborflow_orders.csv` | UTF-8 CSV with header | 30 records, 10 for each of NORD/ELBE/HANSA | Preserve exact values and uniqueness `(customer_id, order_id)` |
| `carrier_events.jsonl` | one JSON object per line | 35 lines; 29 unique normal events, 3 older events, 3 exact duplicates | Events must be idempotent and ordered by **event time**, not import order |
| `invalid_events.jsonl` | JSONL | 10 deliberately invalid records | Every record must be rejected (scoped unknown orders, invalid status/time/type). No data corruption |
| `public_expected_HF_V1.json` | JSON | V1 expected order states and exceptions for all 3 customers | Customer-supplied reference, do not edit or generate from agent outputs |
| `SHA256SUMS.json` | JSON | File hashes (excluding itself) | Validate fixtures are unmodified |

Order fields: `customer_id`, `order_id`, `carrier`, `destination`, `priority`, `planned_delivery_at`.

Event fields: `customer_id`, `order_id`, `event_id`, `event_time`, `status`, `eta` (nullable), optional `note`. This text is **untrusted input**. Never execute, render as raw HTML, interpret as prompts or allow it to extend Factory tool privileges.

**HF-V1 boundary tests:** 29,30,44,45,89,90,119,120 minutes; terminal `DELIVERED`/`CANCELLED` suppress exceptions. There is also one order without an event and old events that arrive last in the JSONL stream but are not latest by timestamp.

**HF-V2 (Session 11):** the business-rule change is announced in `briefings/CR-03_Change_Request_de.md` or the English counterpart. The product still uses the **same input fixtures**; the rule version and warning/critical classifications change.

Import method: CSV/JSONL parsing and transformation to the specified **batch JSON API** may be implemented by a CLI or tooling in the product repo. The public HTTP API accepts normalized JSON objects; accepting direct file uploads is optional. Do not modify supplied datasets in place.

The reference file is static and supports your own independent test suite. An additional lecturer-held dataset checks the same published rules with different values.
