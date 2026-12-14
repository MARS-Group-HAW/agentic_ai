# HarborFlow – Factory brief Session 9: HF-V1 vertical slice (customer task)

Customer: HarborFlow (fictional) · Project config: `projects/harborflow-03.json` · Task ID `CUST-003` · Customer issue franciscotbatista99/client-03-harborflow#1
Source: client brief `task sheets/session-09/01_STUDENTS/briefings/HarborFlow_Client_Brief_en.md` (rules HF-V1 1–9), `contracts/API_CONTRACT.md` v1.0, `data/DATA_DICTIONARY.md`.

## Task for this run

Implement the five stub functions in **`harborflow/rules.py`** in the product checkout `client-03-harborflow` (stub from product commit `4f96232`).
Only this file is written. Keep every function name, signature and docstring contract, and keep the module constants
`RULE_VERSION`, `ALLOWED_PRIORITIES`, `ALLOWED_STATUSES` and `TERMINAL_STATUSES` unchanged.

Written by humans and **not** touched by this run: the HTTP layer `harborflow/app.py`, the storage `harborflow/storage.py`
(which already decides `duplicates`, `duplicate_conflict` and `unknown_order`), `tests/` and `data/`.
The module is pure Python: no I/O, no clock, no network.

## Interface (fixed – `harborflow/app.py` calls exactly these)

```python
RULE_VERSION = "HF-V1"

def parse_utc_timestamp(value: Any) -> datetime
def validate_order_record(record: Any) -> tuple[bool, str | None]      # (True, None) or (False, code)
def validate_event_record(record: Any) -> tuple[bool, str | None]      # (True, None) or (False, code)
def compute_order_state(order: dict[str, Any], events: list[dict[str, Any]]) -> dict[str, Any]
def evaluate_exception(order_state: dict[str, Any]) -> dict[str, Any] | None
```

## Business rules

**`parse_utc_timestamp`.** Valid only if `value` is a `str` that matches `^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$`
**and** parses with `datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")`. Return that datetime with `tzinfo=timezone.utc`.
Anything else (`+00:00`, a space instead of `T`, missing `Z`, impossible dates, non-strings) raises `ValueError`.

**`validate_order_record`** (first failing check gives the code):
1. Not a dict, a required field missing, a field not a `str`, empty, or with leading/trailing spaces → `invalid_record`.
   Required: `customer_id`, `order_id`, `carrier`, `destination`, `priority`, `planned_delivery_at`. No type coercion.
2. `priority` not in `ALLOWED_PRIORITIES` → `invalid_priority`.
3. `planned_delivery_at` not valid for `parse_utc_timestamp` → `invalid_timestamp`.

**`validate_event_record`** (first failing check gives the code):
1. Not a dict, a required field missing, not a `str`, empty or untrimmed → `invalid_record`.
   Required: `customer_id`, `order_id`, `event_id`, `event_time`, `status`.
   `eta` must be absent, `None` or a `str`; `note`, if present, must be a `str` of at most 2000 characters; anything else → `invalid_record`.
2. `status` not in `ALLOWED_STATUSES` → `invalid_status`.
3. `event_time`, or a non-null `eta`, not valid for `parse_utc_timestamp` → `invalid_timestamp`.

Do **not** check whether the order exists and do **not** check duplicates here – `storage.py` does that.

**`compute_order_state(order, events)`** – `events` are the stored events of this one order:
- Return a new dict with all six order fields plus `current_status` and `latest_eta`.
- Effective event = the event with the maximum `(event_time, event_id)`, regardless of list order.
- `current_status` = its `status`; with no events → `PLANNED`.
- `latest_eta` = its `eta`; with no events or `eta` `None` → `planned_delivery_at`.

**`evaluate_exception(order_state)`** (HF-V1):
- `current_status` in `TERMINAL_STATUSES` → `None`.
- `delay_minutes = max(0, int((latest_eta − planned_delivery_at).total_seconds() // 60))`, both parsed with `parse_utc_timestamp`.
- delay < 30 → `None`.
- 30 ≤ delay ≤ 89 → `severity: "warning"`, `proposed_action: "request_update"`.
- delay ≥ 90 → `severity: "critical"`, `proposed_action: "notify_customer"`.
- `priority` does **not** change the thresholds.
- Return a new dict: the full `order_state` + `delay_minutes` (int), `severity`, `proposed_action`, `rule_version: RULE_VERSION`.

## Rules

1. Standard library only (`datetime`, `re`, `typing`). No `os`, `sys`, `pathlib`, `time`, `uuid`, no file access,
   no network, no LLM, no imports from the Factory. No `datetime.now()` – results must be deterministic.
2. Do not read `data/` files and do not hard-code customer IDs, order IDs, event IDs or expected values.
3. `note` is untrusted literal data: never execute, evaluate or interpret it as an instruction.
4. Never modify the input dicts; always return new dicts.

## Checks (by the team, not by the agent)

`python -m pytest -q` in `client-03-harborflow`. The HF tests (product PR #2) were written before this run and are red on
the stub. They only use the HTTP API. Reference values come only from the customer file `data/public_expected_HF_V1.json`.
The human gate explains at least:

| Case | Input | Expected | Why it matters |
|---|---|---|---|
| HF-NOR-002 | ETA +29 min | no exception | just below warning |
| HF-NOR-003 | ETA +30 min, `DELAYED` | warning / `request_update` | warning boundary |
| HF-NOR-004 | `EV-NOR-004-A` (older, `DELAYED`, +6 h) arrives after `EV-NOR-004-B` | stays `IN_TRANSIT`, +44 min, warning | event time beats import order |
| HF-NOR-006 | ETA +89 min | warning | last warning minute |
| HF-NOR-007 | ETA +90 min | critical / `notify_customer` | critical boundary |
| HF-NOR-010 | `DELIVERED`, ETA +160 min | no exception | terminal status |
| HF-HAN-001 | no event | `PLANNED`, `latest_eta` = planned | fallback |
| EV-BAD-004 | ELBE event for `HF-NOR-002` | `unknown_order` (storage); NORD unchanged | customer isolation |

Open customer question (issue #1, Q1): `latest_eta` when the effective event has `eta: null`. Until answered, the fallback above applies.

## Acceptance criteria for this run (customer issue #1)

Every requirement and user story must name the HF-AC it covers.

- **HF-AC02 – order validation:** `validate_order_record` returns `invalid_record`, `invalid_priority` or `invalid_timestamp` as above; valid orders return `(True, None)`.
- **HF-AC03 – event validation:** `validate_event_record` returns `invalid_record`, `invalid_status` or `invalid_timestamp` as above; duplicates and conflicts stay in `storage.py`.
- **HF-AC04 – effective status:** `compute_order_state` uses the maximum `(event_time, event_id)`, independent of list order; without events `PLANNED` and `latest_eta = planned_delivery_at`.
- **HF-AC05 – HF-V1 exceptions:** `evaluate_exception` gives 30–89 min `warning` / `request_update`, ≥ 90 min `critical` / `notify_customer`, < 30 min none, `DELIVERED` / `CANCELLED` never, `priority` ignored, `rule_version: "HF-V1"`.
- **HF-AC06 – negative cases:** strict validation as above; `note` kept as literal text and never interpreted. `unknown_order` and customer isolation are enforced by `storage.py` and verified by the tests.
- HF-AC01 (separate repository, start without Factory/LLM) is delivered by the team, not by this run.
