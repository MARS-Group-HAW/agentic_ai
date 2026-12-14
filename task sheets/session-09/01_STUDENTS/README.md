# HarborFlow – Customer 03 / Kunde 03

You are now delivering a **third product with the Factory you already own**. The Factory and customer application must remain in separate repositories. Your product must run offline and deterministically without any LLM. No added agent count earns points.

**Read in order:** `briefings/HarborFlow_Kundenbriefing_de.md` / `HarborFlow_Client_Brief_en.md`, `contracts/API_CONTRACT.md`, `data/DATA_DICTIONARY.md`, session sheet (09, 10, 11, 12), and the corresponding rubric. The `templates/` directory contains optional evidence structures; actual GitHub URLs and commits must be filled with true values.

Files `data/harborflow_orders.csv` (30 orders), `data/carrier_events.jsonl` (35 messages including identical duplicates and late-arriving old events), `data/invalid_events.jsonl` (10 intentionally invalid records), and `data/public_expected_HF_V1.json` form the binding **public** development basis. Do not modify supplied customer data or expected results. A separate hidden acceptance suite checks the **published contract**, not undocumented requirements.

**Session 12** is a challenge: its complete additional specification and partner sample arrive from the lecturer **during** the session. Do not assume the previous two APIs are being replaced. Preparing a reproducible Factory, test runner, versioned release and cost ledger is permitted.

## Suggested repository structure (product; optional)

```text
client-03-harborflow/
  README.md
  app/                 # HTTP endpoints, business rules
  tests/               # own customer acceptance and negative tests
  data/                # unchanged sample fixtures; do not overwrite
  docs/                 # customer assumptions, review, handover
```

## Evidence location (Factory repository)

```text
evidence/session-09.md
...
evidence/session-12.md
```

Each session index links to a real product commit, Factory commit, task/issue, real model/tool runs, independent tests, human decisions, all known costs including failed runs, and max three next steps. Separate technical release from customer acceptance. If a cost is unknown, record `unknown`, not `0`.
