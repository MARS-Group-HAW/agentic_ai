# HarborFlow HTTP API contract (DE/EN) · v1.0

The API below is **normative** for independent checks. Endpoint paths and JSON field names must match; extra harmless fields are permitted. JSON key order is irrelevant. Product must start locally at a configurable port. A sample cURL command uses `localhost:8000`.

## Import orders / Aufträge

`POST /api/v1/import/orders` with `{ "orders": [ {"customer_id":"NORD","order_id":"HF-NOR-002","carrier":"Seaway Transit","destination":"Hamburg","priority":"standard","planned_delivery_at":"2027-01-18T10:00:00Z"} ] }`

**Success HTTP 200:** `{ "accepted": 1, "duplicates": 0, "rejected": [] }`.

Import accepts valid records independently. Rejected item schema: `{ "index": 0, "code": "invalid_record" }`, where index is **zero-based** within the request. Exact duplicate order keys with identical normalized content count as `duplicates`, conflicting duplicates are `rejected`/`duplicate_conflict`.

Required order fields are all strings: `customer_id`, `order_id`, `carrier`, `destination`, `priority` (`standard|express`), `planned_delivery_at` (strict UTC). Reject untrimmed/empty/invalid types; do not silently coerce.

## Import status events / Ereignisse

`POST /api/v1/import/events` with `{ "events": [ {"customer_id":"NORD","order_id":"HF-NOR-002","event_id":"EV-NOR-002-B","event_time":"2027-01-17T08:24:00Z","status":"IN_TRANSIT","eta":"2027-01-18T10:29:00Z","note":"optional text"} ] }`.

`note` is optional, only a string (max 2000 characters); `eta` may be UTC string or `null`. Required event fields: `customer_id`, `order_id`, `event_id`, `event_time`, `status`; supported statuses: `PICKED_UP`, `IN_TRANSIT`, `DELAYED`, `DELIVERED`, `CANCELLED`.

Duplicate / conflict / unknown-order behavior as brief. Error codes: `invalid_record`, `invalid_timestamp`, `invalid_status`, `invalid_priority`, `unknown_order`, `duplicate_conflict` as appropriate. Top-level missing or invalid `orders`/`events` array ⇒ HTTP 422. Individual record errors ⇒ HTTP 200 with `rejected` entries, no partial write for that record.

## Query orders / Auftragszustand

`GET /api/v1/orders?customer_id=NORD` ⇒

```json
{
  "customer_id": "NORD",
  "orders": [{
    "customer_id":"NORD", "order_id":"HF-NOR-002", "carrier":"Seaway Transit",
    "destination":"Hamburg", "priority":"standard", "planned_delivery_at":"2027-01-18T10:00:00Z",
    "current_status":"IN_TRANSIT", "latest_eta":"2027-01-18T10:29:00Z"
  }]
}
```

The object above is illustrative; the real catalog/fixtures determine carrier and destination. `orders` sorted by `order_id`. No event ⇒ `current_status: PLANNED`; `latest_eta` defaults to planned delivery.

## Query exceptions / Ausnahmen

`GET /api/v1/exceptions?customer_id=NORD` ⇒

```json
{
  "customer_id":"NORD", "rule_version":"HF-V1",
  "exceptions":[{
    "customer_id":"NORD", "order_id":"HF-NOR-003", "carrier":"RailBridge Cargo",
    "destination":"Hamburg", "priority":"standard", "planned_delivery_at":"2027-01-18T11:00:00Z",
    "current_status":"DELAYED", "latest_eta":"2027-01-18T11:30:00Z",
    "delay_minutes":30, "severity":"warning", "proposed_action":"request_update", "rule_version":"HF-V1"
  }]
}
```

The example is illustrative. Each exception must include all order-state fields plus `delay_minutes` (integer), `severity` (`warning|critical`), `proposed_action` (`request_update|notify_customer`) and `rule_version`. Sorted by `order_id`. The only active rule version is HF-V1 through Session 10 and HF-V2 after CR-03 in Session 11; both versions need not run concurrently, but old releases must remain retrievable in Git.

## Human decisions / Menschliche Entscheidungen

`POST /api/v1/decisions` with:

```json
{"customer_id":"NORD","order_id":"HF-NOR-003","action":"request_update",
 "reviewer":"Human reviewer","decision":"approved","reason":"Verified delivery ETA with carrier"}
```

Valid only for a currently existing exception and its current proposed action. Accept `decision: approved|rejected`; `reviewer` and `reason` must be nonempty strings. Successful HTTP 200 creates audit entry and returns the request fields plus `audit_id` (int), `recorded_at` (ISO timestamp) and **`external_notification_sent:false`**. Missing/invalid request ⇒ HTTP 422, mismatched action or nonexception ⇒ HTTP 409. No outbound notification.

`GET /api/v1/audit?customer_id=NORD` ⇒ `{ "customer_id":"NORD", "decisions": [ ...same fields, ordered by audit_id... ] }`. Audit entries remain after reimport; never rewrite history.

## Health / Betrieb

`GET /health` ⇒ `{ "status":"ok", "rule_version":"HF-V1" }` or `HF-V2`. A small browser UI is required by Session 10. Only these endpoints are black-box normative; arbitrary additional routes do not earn points.

## Isolation statement / Sicherheitsgrenze

Customer filters and scoped entity keys ensure **data separation**, not real authorization. Because this synthetic exercise provides no authentication or identity provider, **do not claim production-grade access control**. Tests verify that cross-customer event references cannot affect another customer and returned data is scoped to the requested customer. A production rollout would need authenticated identities/tenant authorization before storing actual customer information.

## Example requests

```bash
curl -s http://127.0.0.1:8000/health
curl -s -X POST http://127.0.0.1:8000/api/v1/import/orders -H 'Content-Type: application/json' -d '{"orders":[]}'
curl -s 'http://127.0.0.1:8000/api/v1/exceptions?customer_id=NORD'
```

**Session 12 partner endpoint contract is intentionally omitted here.** It will be provided during the live challenge.
