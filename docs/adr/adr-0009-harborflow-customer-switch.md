# ADR 0009: Generic Python Implementer Target & HarborFlow (`client-03-harborflow`) Vertical Slice

- **Status:** Accepted
- **Date:** 2026-12-14
- **Author:** Daniil (Architect, Integration)
- **Scope:** Factory (`agentic_ai`) & Customer 03 (`client-03-harborflow`, Session 09 Vertical Slice)

## Context

In Sessions 6–8, `backend_api_engineer.py` hardcoded `quotation/` in `_product_target()` and directly read `quotation/catalog.py`. Onboarding a third customer (`client-03-harborflow`) without copying or modifying Factory agent code per customer requires switching target directories purely via `ProjectConfig`. In addition, Session 8 showed that FastAPI/CLI modules with `import sys` trigger AST safety rejections, whereas pure domain modules using `datetime` pass cleanly.

## Decision

### 1. Customer Switch via Factory Configuration (No Copied Factory)
- Remove the hardcoded `quotation/` prefix check in `src/agents/backend_api_engineer.py` and delegate path enforcement directly to `ProjectConfig.product_file()`, which validates `target.relative_to(product_path.resolve())` and enforces `cfg.allowed_write_paths` (`["harborflow/"]` for `harborflow-03`).
- Replace hardcoded `quotation/catalog.py` loading with optional `product_context_files` in `ProjectConfig` (preserving backward compatibility for HansePack configs while keeping HarborFlow isolated).
- Configure Customer 03 in `projects/harborflow-03.json` (`implementer: "python_module"`, `target_file: "harborflow/rules.py"`, `allowed_write_paths: ["harborflow/"]`, `ac_test_pattern: "def (test_(hf_ac\\d{2})\\w*)"`).
- Separation of responsibilities in `client-03-harborflow`: humans maintain the FastAPI HTTP layer (`harborflow/api.py` / server setup) and CSV/JSONL batch import CLI; the Factory agent implements only the deterministic domain rules module `harborflow/rules.py` using `datetime` (no `os`, `sys`, `pathlib`, network, or LLM calls).

### 2. Data Ingestion, Keys, Ordering & Storage (HF-V1 Vertical Slice)
- **Ingestion path:** Customer CSV (`data/harborflow_orders.csv`) and JSONL (`data/carrier_events.jsonl`, `data/invalid_events.jsonl`) are parsed by the product import tool and sent as normalized batch JSON payloads to `POST /api/v1/import/orders` and `POST /api/v1/import/events`. Supplied fixture files in `data/` remain read-only and verified against `data/SHA256SUMS.json`.
- **Composite keys & isolation:** Orders are uniquely keyed by `(customer_id, order_id)`; events are uniquely keyed by `(customer_id, event_id)` and must reference an existing order of the **same** `customer_id` (otherwise `unknown_order`, zero cross-customer mutation). Identical repeated events increment `duplicates`; same key with differing content yields `duplicate_conflict`.
- **Deterministic state & ordering:** All timestamps are parsed as strict UTC (`YYYY-MM-DDTHH:MM:SSZ`). Current order status and `latest_eta` are determined by the event with the maximum `(event_time, event_id)` pair—independent of arrival/import order—with `PLANNED` (and `latest_eta = planned_delivery_at`) as fallback when no events exist. Queries sort orders/exceptions by `order_id` and audit records chronologically by `audit_id`.
- **Untrusted input:** Event `note` fields are stored and returned strictly as plain string data (max 2000 chars), never evaluated or passed into agent/system instructions.
- **Persistence scope:** Session 09 uses in-memory state within the FastAPI service process to validate the end-to-end vertical slice; PostgreSQL persistence across restarts (`HF-AC09`) is scheduled for Session 10 (pending lecturer confirmation for the S09 in-memory slice).

### 3. Governance & Review Responsibilities
- **Factory change (`allowed_write_paths` generalization):** Implemented by Daniil; security-reviewed by Rafael (verifying repo isolation, path traversal protection, and `note` data handling) and covered by Fatih's Factory tests (`test_project_separation.py`).
- **Product stub, FastAPI endpoints & CI:** Prepared by Rafael; pre-run red acceptance tests written by Fatih from `data/public_expected_HF_V1.json`.
- **Factory run & Human Gate:** Operated by Rafael; reviewed at the human gate by Daniil (verifying diff, pytest suite, and HF-V1 boundaries `NOR-002` 29m, `NOR-003` 30m, `NOR-006` 89m, `NOR-007` 90m), followed by Caitlin's human functional/data review.

## Consequences
- **Positive:** Switching between Nordwerk (`client-01-website`), HansePack (`client-02-quotation`), and HarborFlow (`client-03-harborflow`) requires only a project JSON file while keeping prior customer checkouts frozen and isolated.
- **Trade-off:** Session 09 intentionally defers PostgreSQL persistence, full UI, and decision audit endpoints to Session 10 as permitted by the Session 09 scope.