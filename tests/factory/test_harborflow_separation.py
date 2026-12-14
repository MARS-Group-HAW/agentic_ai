"""Session 9: customer separation Nordwerk / HansePack / HarborFlow and a write area taken from the config (A3).

Written test-first for the Factory change "allowed_write_paths from the config instead of hard-coded quotation/":
- the python_module implementer must be able to write `harborflow/rules.py` for a HarborFlow config,
- it must never write outside the configured area of product 03 (no client-01 / client-02, no data, no tests),
- HansePack keeps working with its own area, and the shipped `projects/harborflow-03.json` is separated.
Agents are mocked (deterministic, no LLM); all checkouts are temporary git repos.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
from pathlib import Path

import pytest
from langchain_core.messages import AIMessage

from src.agents import customer_workflow as cw
from src.agents.backend_api_engineer import ROLE, run_python_implementer, write_python_module
from src.factory.project import FACTORY_ROOT, ProjectConfig, load_project
from src.models.task import EngineeringTask

RULES_STUB = '''from __future__ import annotations

from datetime import datetime
from typing import Any

RULE_VERSION = "HF-V1"


def evaluate_exception(order_state: dict[str, Any]) -> dict[str, Any] | None:
    raise NotImplementedError("HF-V1 rules not implemented yet")
'''
RULES_AGENT = '''from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

RULE_VERSION = "HF-V1"


def _ts(value: str) -> datetime:
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%S%z")  # no .replace(): blocked by the AST check


def evaluate_exception(order_state: dict[str, Any]) -> dict[str, Any] | None:
    if order_state["current_status"] in {"DELIVERED", "CANCELLED"}:
        return None
    minutes = max(0, int((_ts(order_state["latest_eta"]) - _ts(order_state["planned_delivery_at"])).total_seconds() // 60))
    if minutes < 30:
        return None
    severity = "critical" if minutes >= 90 else "warning"
    action = "notify_customer" if severity == "critical" else "request_update"
    return {**order_state, "delay_minutes": minutes, "severity": severity, "proposed_action": action,
            "rule_version": RULE_VERSION}
'''
PRICING_STUB = 'class QuoteError(ValueError):\n    pass\n\n\ndef calculate_quote(items, rule_version="HP-V2"):\n    raise NotImplementedError\n'
BRIEF = "docs/customer-02/brief-t6.md"  # any existing Factory brief; the content is irrelevant for the mocked LLM


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True).stdout


def make_repo(root: Path, files: dict[str, str]) -> Path:
    for rel, content in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(content, encoding="utf-8")
    git(root, "init", "-q")
    git(root, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "add", ".")
    git(root, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "init")
    return root


def snapshot(root: Path) -> dict[str, str]:
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob("*")) if p.is_file() and ".git" not in p.parts}


class FakeLLM:
    def __init__(self, code: str, entrypoint: str = "evaluate_exception") -> None:
        self.reply = json.dumps({"status": "success", "code": code, "entrypoint_name": entrypoint,
                                 "notes": "", "verification_tests": ""})
        self.prompts: list[str] = []

    def invoke(self, messages):
        self.prompts.append("\n".join(str(m.content) for m in messages))
        return AIMessage(content=self.reply)


@pytest.fixture
def nordwerk(tmp_path) -> Path:
    return make_repo(tmp_path / "client-01-website", {
        "site/index.html": "<!doctype html><html lang='de'><title>Nordwerk</title></html>\n",
        "tests/test_site.py": "def test_ac01_name():\n    assert True\n",
    })


@pytest.fixture
def hansepack(tmp_path) -> Path:
    return make_repo(tmp_path / "client-02-quotation", {
        "quotation/__init__.py": "",
        "quotation/pricing.py": PRICING_STUB,
        "tests/test_reference_cases.py": "def test_hp_ac02_q01():\n    assert True\n",
    })


@pytest.fixture
def harborflow(tmp_path) -> Path:
    return make_repo(tmp_path / "client-03-harborflow", {
        "harborflow/__init__.py": "",
        "harborflow/rules.py": RULES_STUB,
        "harborflow/app.py": "# human-written FastAPI app\n",
        "data/harborflow_orders.csv": "customer_id,order_id\nNORD,HF-NOR-001\n",
        "tests/test_hf_v1_reference.py": "def test_hf_ac05_boundaries():\n    assert True\n",
    })


def harborflow_config(product: Path) -> ProjectConfig:
    return ProjectConfig(
        project_id="harborflow-test", customer="HarborFlow (fiktiv)", product_repo="example/client-03-harborflow",
        product_path=product, task_id="HF-T9", brief=BRIEF, implementer="python_module",
        target_file="harborflow/rules.py", allowed_write_paths=["harborflow/"], product_test_paths=["tests"],
        ac_test_pattern=r"def (test_(hf_ac\d{2})\w*)", runs_dir="runs/harborflow-test", reuse_po_output=False,
    )


@pytest.fixture
def harborflow_cfg(harborflow) -> ProjectConfig:
    return harborflow_config(harborflow)


@pytest.fixture
def hansepack_cfg(hansepack) -> ProjectConfig:
    return ProjectConfig(
        project_id="hansepack-test", product_repo="example/client-02-quotation", product_path=hansepack,
        task_id="HP-T8", brief=BRIEF, implementer="python_module", target_file="quotation/pricing.py",
        allowed_write_paths=["quotation/"], product_test_paths=["tests"], runs_dir="runs/hansepack-test",
        reuse_po_output=False,
    )


def task(cfg: ProjectConfig) -> EngineeringTask:
    return EngineeringTask(task_id=cfg.task_id, workflow_id="wf-test", task_type="implementation",
                           description="Implement HF-V1 rules", assigned_role=ROLE, input_files=[cfg.brief])


# --------------------------------------------------------------------------- write area from the config
def test_python_implementer_writes_the_harborflow_rules_module(harborflow, harborflow_cfg, nordwerk, hansepack):
    before_nordwerk, before_hansepack = snapshot(nordwerk), snapshot(hansepack)

    result = run_python_implementer(task(harborflow_cfg), harborflow_cfg, llm=FakeLLM(RULES_AGENT))

    assert result.status == "success", result.error
    assert result.target_file == "harborflow/rules.py"
    assert (harborflow / "harborflow" / "rules.py").read_text(encoding="utf-8").rstrip() == RULES_AGENT.rstrip()
    assert git(harborflow, "status", "--porcelain").split() == ["M", "harborflow/rules.py"]
    assert snapshot(nordwerk) == before_nordwerk and snapshot(hansepack) == before_hansepack


def test_hansepack_still_writes_its_pricing_module(hansepack, hansepack_cfg, harborflow):
    before = snapshot(harborflow)
    agent_code = PRICING_STUB.replace("raise NotImplementedError", "return {'total_cents': 0}")
    result = run_python_implementer(task(hansepack_cfg), hansepack_cfg, llm=FakeLLM(agent_code, "calculate_quote"))
    assert result.status == "success", result.error
    assert git(hansepack, "status", "--porcelain").split() == ["M", "quotation/pricing.py"]
    assert snapshot(harborflow) == before


def test_harborflow_prompt_does_not_carry_hansepack_context(harborflow, harborflow_cfg, tmp_path):
    # a quotation/catalog.py that happens to exist must not leak into a HarborFlow prompt
    (harborflow / "quotation").mkdir()
    (harborflow / "quotation" / "catalog.py").write_text("HANSEPACK_SECRET_CATALOG = 1\n", encoding="utf-8")
    llm = FakeLLM(RULES_AGENT)
    run_python_implementer(task(harborflow_cfg), harborflow_cfg, llm=llm)
    assert "HANSEPACK_SECRET_CATALOG" not in llm.prompts[0]


@pytest.mark.parametrize("path", [
    "quotation/pricing.py",                                  # HansePack area name inside product 03
    "site/index.html",                                       # Nordwerk area name inside product 03
    "../client-02-quotation/quotation/pricing.py",           # escape into the HansePack checkout
    "../client-01-website/site/index.html",                  # escape into the Nordwerk checkout
    "data/harborflow_orders.csv",                            # customer data are not agent-writable
    "tests/test_hf_v1_reference.py",                         # product checks are not agent-writable
    "harborflow/../tests/test_hf_v1_reference.py",           # traversal back out of the area
])
def test_harborflow_config_cannot_write_outside_its_area(harborflow_cfg, path):
    with pytest.raises(PermissionError):
        harborflow_cfg.product_file(path)
    with pytest.raises(PermissionError):
        write_python_module(harborflow_cfg, path, "X = 1\n")


def test_harborflow_config_cannot_write_absolute_paths_of_other_customers(harborflow_cfg, hansepack, nordwerk):
    for target in (hansepack / "quotation" / "pricing.py", nordwerk / "site" / "index.html"):
        with pytest.raises(PermissionError):
            write_python_module(harborflow_cfg, str(target), "X = 1\n")
    assert git(hansepack, "status", "--porcelain") == "" and git(nordwerk, "status", "--porcelain") == ""


def test_harborflow_target_outside_allowed_area_is_rejected(harborflow):
    cfg = harborflow_config(harborflow).model_copy(update={"target_file": "data/harborflow_orders.csv"})
    try:
        result = run_python_implementer(task(cfg), cfg, llm=FakeLLM(RULES_AGENT))
    except PermissionError:
        pass  # refusing loudly is fine
    else:
        assert result.status != "success"
    assert git(harborflow, "status", "--porcelain") == ""


def test_hansepack_config_cannot_write_into_harborflow(hansepack_cfg, harborflow):
    with pytest.raises(PermissionError):
        write_python_module(hansepack_cfg, "../client-03-harborflow/harborflow/rules.py", "X = 1\n")
    assert git(harborflow, "status", "--porcelain") == ""


# --------------------------------------------------------------------------- full workflow, separation
def test_harborflow_run_changes_no_other_customer(harborflow, harborflow_cfg, nordwerk, hansepack, tmp_path):
    before_n, head_n = snapshot(nordwerk), git(nordwerk, "rev-parse", "HEAD")
    before_h, head_h = snapshot(hansepack), git(hansepack, "rev-parse", "HEAD")

    def po(cfg, ctx):
        return {"status": "success", "summary": "s", "requirements": [],
                "user_stories": [{"id": "US1", "description": "HF-V1 exceptions", "acceptance_criteria": [],
                                  "backlog_value": 90}]}

    def implement(cfg, ctx, stories, feedback):
        return run_python_implementer(task(cfg), cfg, stories=stories, feedback=feedback,
                                      llm=FakeLLM(RULES_AGENT)).model_dump()

    def qa(cfg, ctx):
        return {"task_id": ctx.task_id, "verdict": "approved", "summary": "green", "findings": [],
                "test_run": {"exit_code": 0, "passed": 1, "failed": 0, "failed_tests": [], "output_tail": ""}}

    factory = tmp_path / "factory"
    state, run_dir = cw.run_customer_workflow(
        harborflow_cfg, "Daniil", po=po, implement=implement, qa=qa,
        decide=lambda cfg, ctx, st: cw.make_decision(cfg, ctx, st, "approved", visually_checked=True),
        factory_root=factory)

    assert state["decisions"][-1]["release_status"] == "released"
    assert git(harborflow, "status", "--porcelain").split() == ["M", "harborflow/rules.py"]
    assert snapshot(nordwerk) == before_n and git(nordwerk, "rev-parse", "HEAD") == head_n
    assert snapshot(hansepack) == before_h and git(hansepack, "rev-parse", "HEAD") == head_h
    assert run_dir.parent == factory / "runs" / "harborflow-test"
    assert sorted(p.name for p in (factory / "runs").iterdir()) == ["harborflow-test"]


# --------------------------------------------------------------------------- shipped config
def test_shipped_harborflow_config_is_separated(harborflow):
    path = FACTORY_ROOT / "projects" / "harborflow-03.json"
    assert path.is_file(), "projects/harborflow-03.json missing"
    raw = json.loads(path.read_text(encoding="utf-8"))
    cfg = load_project(path, product_path=harborflow)  # real shipped config, pointed at the temp checkout
    assert cfg.project_id.startswith("harborflow")
    assert "client-03-harborflow" in raw["product_path"]
    assert "client-01-website" not in raw["product_path"] and "client-02-quotation" not in raw["product_path"]
    assert cfg.implementer == "python_module" and cfg.target_file.startswith("harborflow/")
    assert cfg.allowed_write_paths and all(p.startswith("harborflow/") for p in cfg.allowed_write_paths)
    assert not any(p.split("/")[0] in {"site", "quotation", "tests", "data", "fixtures"} for p in cfg.allowed_write_paths)
    assert cfg.runs_dir.startswith("runs/harborflow")
    others = [json.loads(p.read_text(encoding="utf-8")) for p in (FACTORY_ROOT / "projects").glob("*.json") if p != path]
    assert cfg.runs_dir not in {c["runs_dir"] for c in others}
    pattern = re.compile(cfg.ac_test_pattern)
    m = pattern.search("def test_hf_ac05_boundaries_29_30_89_90(loaded):")
    assert m and m.group(2) == "hf_ac05"
    assert not pattern.search("def test_hp_ac03_totals(case_id):")
