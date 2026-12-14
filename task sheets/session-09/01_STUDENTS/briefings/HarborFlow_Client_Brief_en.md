# Customer Project 03 – HarborFlow: Transport Exception Management

**Binding initial customer brief for Sessions 9–10 · Business rule HF-V1**

## Customer situation

HarborFlow coordinates transport orders for three fictional B2B customers. Orders arrive as CSV; carrier status messages arrive as JSON Lines. Duplicate messages, late-arriving updates and changing ETA estimates make manual tracking unreliable. We need a small **operational exception dashboard** showing current order state, delay warnings and proposed next actions. A **human must explicitly approve or reject** a proposed action; the application **never sends external notifications**.

Create **a third, independent product repository** (`client-03-harborflow`) by reusing your **existing** agent-based Software Factory. Preserve Nordwerk (customer 01) and HansePack (customer 02) in their separate, unchanged repositories.

## Technical scope

- Synthetic fixture input: `harborflow_orders.csv` (30 orders), `carrier_events.jsonl` (35 messages), `invalid_events.jsonl` (10 intentionally invalid records).
- Deterministic business rules, persistent orders and events, prescribed API; by Session 10 a small usable browser view of customer-scoped exceptions and human decisions.
- Existing course stack: Python 3.12, FastAPI, pytest, GitHub, PostgreSQL preferred for persistence, LangGraph/LangChain and approved local Ollama / university ICC via provider abstraction. Any different persistence for an early local vertical slice needs lecturer approval.
- No real transport systems, credentials, personal data or automated outbound emails. **No LLM is required in the running product**; agentic AI is used to develop and assess the product.
- The independent contract is `contracts/API_CONTRACT.md`, data schema `data/DATA_DICTIONARY.md`.

## Binding HF-V1 rules

1. An order is uniquely identified by `(customer_id, order_id)`. An event by `(customer_id, event_id)`.
2. Exact repeated events are `duplicates` and do not mutate state; same key/different content is rejected with `duplicate_conflict`.
3. An event must reference an order **within the same customer**; otherwise reject with `unknown_order` and never alter another customer.
4. Effective status comes from the **maximum `(event_time, event_id)`**, regardless of import order; before any event use `PLANNED`.
5. All timestamps use UTC `YYYY-MM-DDTHH:MM:SSZ`. Effective ETA comes from the latest effective event, or falls back to the order's planned delivery. No machine-learning ETA prediction.
6. `delay_minutes = max(0, ETA − planned_delivery_at)` in whole minutes; status `DELIVERED` or `CANCELLED` produces no exception.
7. **HF-V1**: warning from **30** to **89** minutes, action `request_update`; critical from **90** minutes inclusive, action `notify_customer`. Below 30 minutes: no exception. The `priority` field does not modify thresholds.
8. Recommendations are **not executed**. An accountable human records `approved`/`rejected`, name and reason; both outcomes create append-only audit entries. The app must report that no external notification was sent.
9. Each import reports accepted/duplicates/rejected independently; bad individual records must not damage valid ones. `note` fields are untrusted literal data and never executable commands or agent instructions.

Sort order states/exceptions by `order_id`, audit entries by creation order. The API, UI and audit must be mutually consistent.

## Binding acceptance criteria (HF-AC01–HF-AC09)

| ID | Evidence to deliver | Due |
|---|---|---|
| **HF-AC01** | Separate product repository; startup without Factory or LLM | T9 slice; T10 complete |
| **HF-AC02** | Correct scoped CSV order import and query | T9 slice; T10 complete |
| **HF-AC03** | Correct JSONL event import, duplicates and conflicts | T9 slice; T10 complete |
| **HF-AC04** | Status by effective event timestamp, PLANNED fallback | T9 slice; T10 complete |
| **HF-AC05** | HF-V1 30/90-minute exceptions, terminal states and action proposals | T9 slice; T10 complete |
| **HF-AC06** | Invalid input, cross-customer references, untrusted note handling | T9 negative check; T10 complete |
| **HF-AC07** | Small usable scoped browser view | T10 |
| **HF-AC08** | Human approved/rejected decisions, append-only audit, no notification | T10 |
| **HF-AC09** | Persistence after restart, reproducible tests, versioned candidate/review | T10 |

**HF-AC10** (CR-03 / HF-V2) is disclosed at Session 11; **HF-AC11** (CR-04 partner integration) is disclosed only during Session 12.

## Deliveries

Session 9: independent third-product repository, a functioning end-to-end vertical slice (order import + event import + status + at least one correct exception), real Factory/tool use, cost baseline, one negative test.

Session 10: persistence across restart, complete customer fixtures and HF-V1 expectations, duplicate/out-of-order/invalid records, browser UI, human decisions + immutable audit, independent security/quality gate and final HF-V1 release candidate.

Session 11: a separately announced CR-03 threshold change and a controlled Factory improvement experiment; no early claim of a positive economic result.

Session 12: previously unreleased change specification delivered during the session, blind acceptance, responsible release/no-go and a Factory Passport, **without presentation slides**.

## Accountability and credits

Human review must be tied to the exact product commit and timestamp. Instructor/customer acceptance is separate from internal approval and pending until explicitly recorded. Course cost model: 100 Credits per human hour; 1 Credit per agent call plus 0.01 per second, 0.02/1000 input tokens, 0.04/1000 output tokens; 1 Credit per **every CI workflow run including failures**. Report unknown costs as `unknown`, not zero. Approved Ollama/university ICC only; other providers require explicit permission.
