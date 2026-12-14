# Assessment Rubric Session 9 – Software Factory / HarborFlow

**Ungraded project · Formative feedback · 100 points · Version 1.0**

Same as Sessions 6–8: credit only student evidence beyond starter; real traces can substitute for live reruns but mock tests never prove actual model execution. Use only **10/5/0** for 10-point criteria and **5/3/0** for 5-point criteria. Partial scores require meaningful proven progress and a specified missing element. Mark inaccessible evidence unknown; no secret caps or penalties; no early application of later requirements. Flag committed secrets. Human review is required for UI/accountability.

**Overall fully achieved** only if **score ≥ 70/100**, **A ≥ 28/40**, **C ≥ 10/20** and **all four objectives achieved**. Otherwise partial if progress exists, not achieved with none; decisive unknowns mean pending.

## Einzelkriterien / Criteria

| ID | Max | Complete evidence | Evidence |
|---|---:|---|---|
| A1 | 10 | Existing central Factory workflow switches to customer 03 via project configuration; previous products remain separate. | Factory commit, task, trace, code/test |
| A2 | 10 | Real LLM/tool run, two structured collaborating capabilities, substantial product diff and documented human intervention. | Factory commit, task, trace, code/test |
| A3 | 10 | Provable customer scoping, cross-customer negative check and agent writes restricted to product 03. | Factory commit, task, trace, code/test |
| A4 | 10 | New task has independent business tests and technical gate; invalid state prevents release. | Factory commit, task, trace, code/test |
| B1 | 5 | CSV order imported under contract and retrievable via API. | Product, fixture, API/UI, pytest |
| B2 | 5 | JSONL event imported and assigned to correct customer-scoped order. | Product, fixture, API/UI, pytest |
| B3 | 5 | Effective status uses event time, not import order; correct PLANNED fallback. | Product, fixture, API/UI, pytest |
| B4 | 5 | HF-V1 warning/critical correct, including boundary and terminal status. | Product, fixture, API/UI, pytest |
| B5 | 5 | Integrated, observable end-to-end API vertical slice with error case. | Product, fixture, API/UI, pytest |
| B6 | 5 | Independent product repo, unchanged customer data, standalone start and tests. | Product, fixture, API/UI, pytest |
| C1 | 5 | Project-switch measurement with starting/result commits, human time and actual iterations. | Raw costs, experiment, comparison |
| C2 | 5 | Daily costs cover agent/CI runs and human effort, including explicit unknowns. | Raw costs, experiment, comparison |
| C3 | 5 | Evidence of genuine reuse versus HarborFlow-specific work. | Raw costs, experiment, comparison |
| C4 | 5 | Reasoned T9–T12 credit budget and bottleneck/risk analysis, no invented cash ROI. | Raw costs, experiment, comparison |
| D1 | 5 | Customer questions/assumptions and named review of concrete result recorded. | Approval, handoff, session index |
| D2 | 5 | `evidence/session-09.md` links real Factory/product commits, tests, run, costs and next step. | Approval, handoff, session index |

## Learning objectives (assess separately)

| Objective | Required scores | Additional condition |
|---|---|---|
| L9.1 | A1 = 10; A2 = 10 | Echte Wiederverwendung / genuine reuse |
| L9.2 | B1 = 5; B2 = 5; B3 ≥ 3 | Integrierter Vertical Slice / integrated vertical slice |
| L9.3 | A3 ≥ 5; A4 ≥ 5 | Begrenzte Rechte, Gate / scope and gate |
| L9.4 | C1 ≥ 3; C2 ≥ 3; C3 ≥ 3; D2 ≥ 3 | Belegter Projektwechsel / evidenced project switch |

**A Factory 40 · B Customer Product 30 · C Measurement/Learning 20 · D Accountability 10 = 100.**

## Evaluation record

Team, session, exact Factory/product commit IDs and freeze timestamp; each of 16 criteria with observed evidence, category totals, four objective statuses (`achieved/partial/not achieved/unknown`), daily decision and up to 3 prioritized actions. **An accountable no-go can earn full accountability/rollback points under D1/B6 but does not replace actual functionality in B1–B5.**
