# Session 9 – Third Customer, Same Software Factory

**10:00–15:00 · HarborFlow · HF-V1 · Customer 03**

**Objectives:** L9.1 demonstrable Factory reuse for customer 03; L9.2 integrate CSV+JSONL into a correct vertical slice; L9.3 maintain customer isolation and working quality gates; L9.4 measure project-switch effort and risk.

## Schedule and deliverables

**10:00–10:20 — Clarify customer request.** Read the client brief, API contract and dictionary. Submit up to **five genuine customer questions** in a GitHub issue; distinguish assumptions from customer rules. The instructor answers from the same FAQ for all teams. Create a separate `client-03-harborflow` product repository and retain unchanged, accessible Nordwerk/HansePack states.

**10:20–11:00 — Plan a vertical slice.** Short ADR specifying how the existing Factory switches project configuration, how CSV orders and JSONL events enter the product, scoped identifiers, event-time ordering, tests and review responsibility. Do **not** copy or rebuild the Factory.

**11:00–12:20 — Real Factory customer delivery.** Run an approved real LLM with a real tool; show a structured exchange between at least two distinct agent capabilities (e.g. requirements → backend/QA), a substantial attributable product diff and explicit human intervention/review. Import at least one valid order and event and query its effective status through the prescribed API.

**12:20–12:50 — Break.**

**12:50–13:55 — Validate business core.** Implement HF-V1 warning/critical cases; test one warning, one critical, a stale later-arriving event and a cross-customer unknown-order rejection. Compare with the **customer's** `public_expected_HF_V1.json`, not agent-generated expectations. Return informative errors; a full UI/persistence solution is **not due yet**.

**13:55–14:35 — Switch effort and costs.** Distinguish reused Factory capabilities from customer-specific engineering. Record human time by category, actual agent calls and all GitHub CI runs including failures. Set a reasoned team budget for T9–T12.

**14:35–15:00 — Freeze.** Link real Factory/product commits, customer issue, run/traces, tests, human review, costs, risks and max three next steps in `evidence/session-09.md`.

**Not required today:** full UI, all negative cases, decision audit, production deployment or extra agent count.
