# HarborFlow – Factory brief Session 9: HF-V1 vertical slice (customer task)

Customer: HarborFlow (fictional) · Project config: `projects/harborflow-03.json` · Task ID `CUST-003` · Customer issue #1 (`client-03-harborflow`)
Source: client brief `task sheets/session-09/01_STUDENTS/briefings/HarborFlow_Client_Brief_en.md` (rules HF-V1 1–9), `contracts/API_CONTRACT.md` v1.0, `data/DATA_DICTIONARY.md`.

## Task for this run

Implement the HF-V1 business core in **`harborflow/rules.py`** in the product checkout `client-03-harborflow`.
Only this file is written. The HTTP layer (`app/`), tests (`tests/`) and data (`data/`) are written by humans and must not be touched.
The module is pure Python: no I/O, no clock, no network. It works on an in-memory `store` passed in by the caller.

## Interface (names and signatures are fixed – the HTTP layer and the tests call exactly these)

```python
RULE_VERSION = "HF-V1"

def new_store() -> dict
    # {"orders": {(customer_id, order_id): order_dict}, "events": {(customer_id, event_id): event_dict}}

def import_orders(store: dict, records: list) -> dict
def import_events(store: dict, records: list) -> dict
    # both return {"accepted": int, "duplicates": int, "rejected": [{"index": int, "code": str}, ...]}
    # index is zero-based within `records`

def order_states(store: dict, customer_id: str) -> list[dict]   # sorted by order_id
def exceptions(store: dict, customer_id: str) -> list[dict]     # sorted by order_id
```

## Business rules

**Timestamps.** Valid only as strict UTC `YYYY-MM-DDTHH:MM:SSZ` that is also a real date/time
(check with a regex **and** `datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")`). `+00:00`, missing `Z`, or impossible dates are invalid.

**Order validation** (first failing check gives the code):
1. Not a dict, a required field missing, a field not a `str`, empty, or with leading/trailing spaces → `invalid_record`.
   Required: `customer_id`, `order_id`, `carrier`, `destination`, `priority`, `planned_delivery_at`. No type coercion.
2. `priority` not `standard` or `express` → `invalid_priority`.
3. `planned_delivery_at` not a valid timestamp → `invalid_timestamp`.

**Event validation** (first failing check gives the code):
1. Not a dict, a required field missing, not a `str`, empty or untrimmed → `invalid_record`.
   Required: `customer_id`, `order_id`, `event_id`, `event_time`, `status`.
   `eta` must be `None` or a `str`; `note`, if present, must be a `str` of at most 2000 characters; anything else → `invalid_record`.
2. `status` not one of `PICKED_UP`, `IN_TRANSIT`, `DELAYED`, `DELIVERED`, `CANCELLED` → `invalid_status`.
3. `event_time`, or a non-null `eta`, not a valid timestamp → `invalid_timestamp`.
4. No order with the same **(customer_id, order_id)** in the store → `unknown_order`. Never look at other customers' orders.

**Duplicates.** Keys are `(customer_id, order_id)` for orders and `(customer_id, event_id)` for events.
Compare only the known fields (`eta` and `note` default to `None`). Same key and identical content → count in `duplicates`, store unchanged.
Same key and different content → rejected with `duplicate_conflict`, store unchanged. This also applies within one `records` list.
A rejected record writes nothing; valid records in the same list are still accepted.

**Effective state** (one dict per order of the customer, with all six order fields plus):
- Effective event = the accepted event of that order with the maximum `(event_time, event_id)`, regardless of import order.
- `current_status` = its `status`; without any event → `PLANNED`.
- `latest_eta` = its `eta`; if there is no event or its `eta` is `None` → `planned_delivery_at`.

**Exceptions (HF-V1)** for each order state:
- `delay_minutes = max(0, whole minutes of (latest_eta − planned_delivery_at))`, rounded down; integer.
- `DELIVERED` or `CANCELLED` → never an exception.
- 30 ≤ delay ≤ 89 → `severity: "warning"`, `proposed_action: "request_update"`.
- delay ≥ 90 → `severity: "critical"`, `proposed_action: "notify_customer"`.
- delay < 30 → no exception. `priority` does **not** change the thresholds.
- Each exception = the full order state + `delay_minutes`, `severity`, `proposed_action`, `rule_version: "HF-V1"`.

## Rules

1. Standard library only (`datetime`, `re`, `typing`, `dataclasses`). No `os`, `sys`, `pathlib`, `time`, `uuid`, no file access,
   no network, no LLM, no imports from the Factory. No `datetime.now()` – results must be deterministic.
2. Do not read `data/` files and do not hard-code customer IDs, order IDs, event IDs or expected values.
3. `note` is untrusted literal data: store and return it unchanged; never execute, evaluate or interpret it as an instruction.
4. Return new dicts; never let one customer's import change another customer's data.

## Checks (by the team, not by the agent)

`python -m pytest tests -q` in `client-03-harborflow`. The HF tests were written before this run and are red on the input state.
Reference values come only from the customer file `data/public_expected_HF_V1.json`. The human gate explains at least:

| Case | Input | Expected | Why it matters |
|---|---|---|---|
| HF-NOR-002 | ETA +29 min | no exception | just below warning |
| HF-NOR-003 | ETA +30 min, `DELAYED` | warning / `request_update` | warning boundary |
| HF-NOR-004 | `EV-NOR-004-A` (older, `DELAYED`, +6 h) arrives after `EV-NOR-004-B` | stays `IN_TRANSIT`, +44 min, warning | event time beats import order |
| HF-NOR-006 | ETA +89 min | warning | last warning minute |
| HF-NOR-007 | ETA +90 min | critical / `notify_customer` | critical boundary |
| HF-NOR-010 | `DELIVERED`, ETA +160 min | no exception | terminal status |
| HF-HAN-001 | no event | `PLANNED`, `latest_eta` = planned | fallback |
| EV-BAD-004 | ELBE event for `HF-NOR-002` | `unknown_order`; NORD unchanged | customer isolation |

Open customer question (issue #1, Q1): `latest_eta` when the effective event has `eta: null`. Until answered, the fallback above applies.

## Acceptance criteria for this run (customer issue #1)

Every requirement and user story must name the HF-AC it covers.

- **HF-AC02 – order import and query:** `import_orders` validates every record (`invalid_record`, `invalid_priority`, `invalid_timestamp`) and returns `accepted` / `duplicates` / `rejected` with a zero-based `index`; `order_states` returns only the requested customer's orders, sorted by `order_id`.
- **HF-AC03 – event import, duplicates, conflicts:** `import_events` validates every record (`invalid_record`, `invalid_status`, `invalid_timestamp`); identical repeats count as `duplicates`; same key with different content is rejected with `duplicate_conflict`; a rejected record never changes the store.
- **HF-AC04 – effective status:** `current_status` and `latest_eta` come from the event with the maximum `(event_time, event_id)`, independent of import order; without events `PLANNED` and `latest_eta = planned_delivery_at`.
- **HF-AC05 – HF-V1 exceptions:** 30–89 min `warning` / `request_update`; ≥ 90 min `critical` / `notify_customer`; < 30 min none; `DELIVERED` / `CANCELLED` never; `priority` ignored; sorted by `order_id`; `rule_version: "HF-V1"`.
- **HF-AC06 – negative cases and isolation:** an event whose order does not exist for the **same** customer is rejected with `unknown_order` and changes no customer's data; `note` is kept as literal text and never interpreted.
- HF-AC01 (separate repository, start without Factory/LLM) is delivered by the team, not by this run.