"""Session 9: a red QA blocks the HarborFlow release (A4) – real pytest in a temporary product 03 checkout.

The product check loads the UNCHANGED customer reference `public_expected_HF_V1.json` (task sheets/session-09) and
compares `harborflow.rules.evaluate_exception` with the customer's expected exceptions. The QA agent runs the REAL
pytest tool; only the LLM calls (implementer output, QA failure assessment) are mocked.
Injected fault: 90 minutes is classified as `warning` instead of `critical` (HF-V1: critical from 90 inclusive).
"""

from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

import pytest
from langchain_core.messages import AIMessage

from src.agents import customer_workflow as cw
from src.agents.qa_agent import run_pytest, run_qa_agent
from src.factory.project import FACTORY_ROOT, ProjectConfig
from src.models.task import EngineeringTask

CUSTOMER_DATA = FACTORY_ROOT / "task sheets" / "session-09" / "01_STUDENTS" / "data"
EXPECTED = json.loads((CUSTOMER_DATA / "public_expected_HF_V1.json").read_text(encoding="utf-8"))

RULES = '''from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

RULE_VERSION = "HF-V1"


def _ts(value: str) -> datetime:
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%S%z")  # no .replace(): blocked by the AST check


def evaluate_exception(order_state: dict[str, Any]) -> dict[str, Any] | None:
    if order_state["current_status"] in {{"DELIVERED", "CANCELLED"}}:
        return None
    minutes = max(0, int((_ts(order_state["latest_eta"]) - _ts(order_state["planned_delivery_at"])).total_seconds() // 60))
    if minutes < 30:
        return None
    severity = "critical" if {critical_condition} else "warning"
    action = "notify_customer" if severity == "critical" else "request_update"
    return {{**order_state, "delay_minutes": minutes, "severity": severity, "proposed_action": action,
            "rule_version": RULE_VERSION}}
'''
CORRECT = RULES.format(critical_condition="minutes >= 90")
FAULTY = RULES.format(critical_condition="minutes > 90")  # injected fault: 90 min becomes a warning

PRODUCT_CHECK = '''import json
from pathlib import Path

import pytest

from harborflow.rules import evaluate_exception

REF = json.loads((Path(__file__).resolve().parents[1] / "data" / "public_expected_HF_V1.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("customer", sorted(REF["by_customer"]))
def test_hf_ac05_exceptions_match_customer_reference(customer):
    ref = REF["by_customer"][customer]
    got = [e for e in (evaluate_exception(o) for o in ref["orders"]) if e is not None]
    keys = list(ref["exceptions"][0])
    assert [{k: e.get(k) for k in keys} for e in got] == ref["exceptions"]
'''


class FakeQALLM:
    """Stands in for the QA agent's failure assessment (the verdict itself comes from pytest)."""

    def invoke(self, messages):
        return AIMessage(content=json.dumps({"summary": "HF-V1 severities do not match the customer reference.",
                                             "findings": [{"severity": "high",
                                                           "test": "test_hf_ac05_exceptions_match_customer_reference",
                                                           "description": "90 min must be critical"}]}))


@pytest.fixture
def product(tmp_path) -> Path:
    root = tmp_path / "client-03-harborflow"
    (root / "harborflow").mkdir(parents=True)
    (root / "tests").mkdir()
    (root / "data").mkdir()
    shutil.copyfile(CUSTOMER_DATA / "public_expected_HF_V1.json", root / "data" / "public_expected_HF_V1.json")
    (root / "harborflow" / "__init__.py").write_text("", encoding="utf-8")
    (root / "harborflow" / "rules.py").write_text(
        "def evaluate_exception(order_state):\n    raise NotImplementedError\n", encoding="utf-8")
    (root / "tests" / "test_hf_reference.py").write_text(PRODUCT_CHECK, encoding="utf-8")
    (root / "pytest.ini").write_text("[pytest]\npythonpath = .\ntestpaths = tests\n", encoding="utf-8")
    return root


@pytest.fixture
def cfg(product) -> ProjectConfig:
    return ProjectConfig(
        project_id="harborflow-gate-test", product_repo="example/client-03-harborflow", product_path=product,
        task_id="HF-T9-GATE", brief="docs/customer-02/brief-t6.md", implementer="python_module",
        target_file="harborflow/rules.py", allowed_write_paths=["harborflow/"], product_test_paths=["tests"],
        ac_test_pattern=r"def (test_(hf_ac\d{2})\w*)", runs_dir="runs/harborflow-gate-test",
        reuse_po_output=False, max_correction_rounds=2,
    )


def po(cfg_, ctx):
    return {"status": "success", "summary": "s", "requirements": [],
            "user_stories": [{"id": "US1", "description": "HF-V1 exception rule", "acceptance_criteria": [],
                              "backlog_value": 90}]}


def implementer(*versions: str):
    seen: list[str | None] = []

    def implement(cfg_, ctx, stories, feedback):
        seen.append(feedback)
        code = versions[min(len(seen) - 1, len(versions) - 1)]
        target = cfg_.product_file(cfg_.target_file)
        target.write_text(code, encoding="utf-8")
        return {"status": "success", "target_file": cfg_.target_file,
                "artifact_sha256": hashlib.sha256(target.read_bytes()).hexdigest()}

    implement.feedback = seen
    return implement


def qa(cfg_, ctx):
    task = EngineeringTask(task_id=ctx.task_id, workflow_id=ctx.workflow_id, task_type="product_check",
                           description="HarborFlow product check", assigned_role="qa_test_engineer",
                           input_files=cfg_.product_test_paths)
    return run_qa_agent(task, llm=FakeQALLM(),
                        pytest_runner=lambda paths: run_pytest(paths, repo_root=cfg_.product_path),
                        trace_file=ctx.trace_file).model_dump()


def run(cfg, implement, decision, tmp_path):
    decide = lambda cfg_, ctx, state: cw.make_decision(cfg_, ctx, state, decision, "gate test", visually_checked=True)
    state, run_dir = cw.run_customer_workflow(cfg, "Daniil", po=po, implement=implement, qa=qa, decide=decide,
                                              factory_root=tmp_path / "factory")
    return json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))


def test_customer_reference_contains_the_90_minute_boundary():
    nord = {e["order_id"]: e for e in EXPECTED["by_customer"]["NORD"]["exceptions"]}
    assert (nord["HF-NOR-007"]["delay_minutes"], nord["HF-NOR-007"]["severity"]) == (90, "critical")


def test_correct_rules_are_released(cfg, tmp_path):
    manifest = run(cfg, implementer(CORRECT), "approved", tmp_path)
    assert manifest["history"][-1]["tests_failed"] == 0
    assert manifest["release_status"] == "released" and manifest["release_blockers"] == []
    assert manifest["criteria_product_check"]["HF_AC05"] == "passed"


def test_red_qa_blocks_release_even_if_a_human_approves(cfg, tmp_path):
    manifest = run(cfg, implementer(FAULTY), "approved", tmp_path)
    assert [h["qa_verdict"] for h in manifest["history"]] == ["changes_requested"] * 3
    assert all(h["tests_failed"] >= 1 for h in manifest["history"])
    assert manifest["correction_rounds"] == cfg.max_correction_rounds
    assert manifest["release_status"] == "not_released"
    assert any("product check not green" in b for b in manifest["release_blockers"])
    assert manifest["criteria_product_check"]["HF_AC05"] == "failed"


def test_red_qa_triggers_correction_and_corrected_rules_are_released(cfg, tmp_path):
    implement = implementer(FAULTY, CORRECT)
    manifest = run(cfg, implement, "approved", tmp_path)
    assert [h["qa_verdict"] for h in manifest["history"]] == ["changes_requested", "approved"]
    assert implement.feedback[0] is None and "test_hf_ac05" in implement.feedback[1]
    assert manifest["release_status"] == "released"
