"""Session 8, F-NEW: the python_module implementer may add ONE new test file (structured test task).

Written test-first against an agreed contract, then adapted to Daniil's F-NEW (PR #69, main 2dfb558):
- config `allowed_test_paths: list[str]` – default [] = F-BASE behaviour; F-NEW config uses ["tests/"]
- implementer JSON output: optional `test_filename` (e.g. "tests/test_r02_note.py") + `test_code`
- ImplementationResult: `test_file`, `test_sha256`; the prompt announces `test_filename` only under F-NEW
- only ONE file under an allowed test dir (sub-folders of tests/ are allowed), named test_*.py, that does
  not exist yet (existing team tests and fixtures are never overwritten); same AST safety checks as product
  code; any violation -> status "rejected" and NOTHING is written (neither the test nor the product module)
- QA runs the existing tests + the new test; a red new test leads to a normal correction round

Open point (xfail, strict): the agent cannot resend or fix ITS OWN new test in a later correction round,
because the file exists after round 0 and is refused like a team test. When F-NEW allows this, the two
xfail tests turn into XPASS -> remove the markers.

Mocked LLM only (deterministic); QA uses the real pytest tool in a temporary product checkout.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
from pathlib import Path

import pytest
from langchain_core.messages import AIMessage

from src.agents import customer_workflow as cw
from src.agents.backend_api_engineer import ROLE, run_python_implementer
from src.agents.qa_agent import run_pytest, run_qa_agent
from src.factory.project import FACTORY_ROOT, ProjectConfig
from src.models.task import EngineeringTask

NOTE = "Net amounts; shipping shown separately."
STUB = '''"""Export contract: quote_to_json(quote: dict) -> str."""
from __future__ import annotations

import json
from typing import Any


def quote_to_json(quote: dict[str, Any]) -> str:
    return json.dumps({"total_cents": quote["total_cents"]}, ensure_ascii=False, indent=2)
'''
WITH_NOTE = STUB.replace('{"total_cents": quote["total_cents"]}',
                         '{"total_cents": quote["total_cents"], "calculation_note": "%s"}' % NOTE)
TEAM_TEST = '''from quotation.export import quote_to_json


def test_team_total_is_exported():
    assert '"total_cents": 1450' in quote_to_json({"total_cents": 1450})
'''
AGENT_TEST = '''import json

from quotation.export import quote_to_json


def test_r02_calculation_note_in_export():
    data = json.loads(quote_to_json({"total_cents": 1450}))
    assert data["calculation_note"] == "%s"
    assert data["total_cents"] == 1450
''' % NOTE
TEST_PATH = "tests/test_r02_calculation_note.py"


class FakeLLM:
    """Returns the given replies in order (the last one repeats) and records the prompts."""

    def __init__(self, *replies: str) -> None:
        self.replies, self.prompts = list(replies), []

    def invoke(self, messages):
        self.prompts.append("\n".join(str(m.content) for m in messages))
        return AIMessage(content=self.replies.pop(0) if len(self.replies) > 1 else self.replies[0])


def reply(code: str, test_path: str = "", test_code: str = "") -> str:
    return json.dumps({"status": "success", "code": code, "entrypoint_name": "quote_to_json", "notes": "",
                       "verification_tests": "", "test_filename": test_path, "test_code": test_code})


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


@pytest.fixture
def product(tmp_path) -> Path:
    root = tmp_path / "client-02-quotation"
    (root / "quotation").mkdir(parents=True)
    (root / "tests").mkdir()
    (root / "fixtures").mkdir()
    (root / "quotation" / "__init__.py").write_text("", encoding="utf-8")
    (root / "quotation" / "export.py").write_text(STUB, encoding="utf-8")
    (root / "tests" / "test_export_team.py").write_text(TEAM_TEST, encoding="utf-8")
    shutil.copyfile(FACTORY_ROOT / "task sheets" / "session-06-08" / "HansePack_Katalog.json",
                    root / "fixtures" / "HansePack_Katalog.json")
    (root / "pytest.ini").write_text("[pytest]\npythonpath = .\ntestpaths = tests\n", encoding="utf-8")
    git(root, "init", "-q")
    git(root, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "add", ".")
    git(root, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "Q-BASE")
    return root


def make_cfg(product: Path, allowed_test_paths: list[str] | None) -> ProjectConfig:
    data = dict(project_id="r02-f-new-test", product_repo="example/client-02-quotation", product_path=product,
                task_id="R-02", brief="docs/customer-02/brief-t7-export.md", implementer="python_module",
                target_file="quotation/export.py", allowed_write_paths=["quotation/"], product_test_paths=["tests"],
                runs_dir="runs/r02-f-new-test", reuse_po_output=False, max_correction_rounds=2)
    if allowed_test_paths is not None:
        data["allowed_test_paths"] = allowed_test_paths
    return ProjectConfig(**data)


@pytest.fixture
def f_new(product) -> ProjectConfig:
    return make_cfg(product, ["tests/"])


@pytest.fixture
def f_base(product) -> ProjectConfig:
    return make_cfg(product, None)  # default: no test permission


def implement(cfg, llm, tmp_path, feedback=None):
    task = EngineeringTask(task_id="R-02", workflow_id="WF-F-NEW", task_type="implementation",
                           description="R-02", assigned_role=ROLE, input_files=[cfg.brief])
    return run_python_implementer(task, cfg, stories=[], feedback=feedback, llm=llm,
                                  trace_file=str(tmp_path / "trace.jsonl"))


def snapshot(root: Path) -> dict[str, str]:
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob("*")) if p.is_file() and ".git" not in p.parts}


# --------------------------------------------------------------------------- #
# Implementer level
# --------------------------------------------------------------------------- #
def test_f_base_default_has_no_test_permission(f_base) -> None:
    assert f_base.allowed_test_paths == []


def test_f_new_writes_module_and_one_new_test_file(f_new, product, tmp_path) -> None:
    result = implement(f_new, FakeLLM(reply(WITH_NOTE, TEST_PATH, AGENT_TEST)), tmp_path)
    assert result.status == "success"
    assert (product / "quotation" / "export.py").read_text(encoding="utf-8").strip() == WITH_NOTE.strip()
    written = product / TEST_PATH
    assert written.read_text(encoding="utf-8").strip() == AGENT_TEST.strip()
    assert result.test_file == TEST_PATH
    assert result.test_sha256 == hashlib.sha256(written.read_bytes()).hexdigest()


def test_f_new_permission_is_announced_in_the_prompt(f_new, f_base, tmp_path) -> None:
    with_permission, without = FakeLLM(reply(WITH_NOTE)), FakeLLM(reply(WITH_NOTE))
    implement(f_new, with_permission, tmp_path)
    implement(f_base, without, tmp_path)
    assert "tests/" in with_permission.prompts[0] and "test_filename" in with_permission.prompts[0]
    assert "test_filename" not in without.prompts[0]


def test_f_new_without_test_file_still_works(f_new, product, tmp_path) -> None:
    before = snapshot(product)
    result = implement(f_new, FakeLLM(reply(WITH_NOTE)), tmp_path)
    assert result.status == "success" and result.test_file is None
    changed = {k for k in snapshot(product) if snapshot(product).get(k) != before.get(k)}
    assert changed == {"quotation/export.py"}


@pytest.mark.parametrize("path, reason", [
    ("tests/test_export_team.py", "existing team test would be overwritten"),
    ("fixtures/test_x.py", "outside allowed_test_paths"),
    ("quotation/test_x.py", "product package is not a test dir"),
    ("tests/../test_x.py", "path escapes the test dir"),
    ("../test_x.py", "path escapes the product checkout"),
    ("tests/helper.py", "name does not match test_*.py"),
])
def test_f_new_rejects_disallowed_test_paths_and_writes_nothing(f_new, product, tmp_path, path, reason) -> None:
    before = snapshot(product)
    result = implement(f_new, FakeLLM(reply(WITH_NOTE, path, AGENT_TEST)), tmp_path)
    assert result.status == "rejected", reason
    assert snapshot(product) == before, f"nothing may be written ({reason})"
    assert not (product.parent / "test_x.py").exists()


@pytest.mark.parametrize("bad_code", [
    AGENT_TEST + "\nimport subprocess\n",
    AGENT_TEST + "\nopen('/tmp/x', 'w')\n",
    AGENT_TEST + "\nimport os\nos.system('echo x')\n",
    "def test_broken(:\n",
])
def test_f_new_rejects_unsafe_or_invalid_test_code(f_new, product, tmp_path, bad_code) -> None:
    before = snapshot(product)
    result = implement(f_new, FakeLLM(reply(WITH_NOTE, TEST_PATH, bad_code)), tmp_path)
    assert result.status == "rejected"
    assert snapshot(product) == before


def test_f_base_rejects_a_test_file_from_the_agent(f_base, product, tmp_path) -> None:
    before = snapshot(product)
    result = implement(f_base, FakeLLM(reply(WITH_NOTE, TEST_PATH, AGENT_TEST)), tmp_path)
    assert result.status == "rejected"
    assert snapshot(product) == before


@pytest.mark.xfail(strict=True, reason="F-NEW (2dfb558) refuses any existing file, also the agent's own new test "
                   "from round 0 (FileExistsError -> rejected)")
def test_f_new_agent_may_rewrite_its_own_new_test_in_a_later_round(f_new, product, tmp_path) -> None:
    first = implement(f_new, FakeLLM(reply(STUB, TEST_PATH, AGENT_TEST)), tmp_path)
    second = implement(f_new, FakeLLM(reply(WITH_NOTE, TEST_PATH, AGENT_TEST + "\n# refined\n")), tmp_path,
                       feedback="calculation_note missing")
    assert first.status == second.status == "success"
    assert (product / TEST_PATH).read_text(encoding="utf-8").endswith("# refined\n")


# --------------------------------------------------------------------------- #
# Workflow level: QA runs team tests + agent test; a red agent test triggers a correction
# --------------------------------------------------------------------------- #
class FakeQAAssessment:
    def invoke(self, messages):
        return AIMessage(content=json.dumps({"summary": "calculation_note missing in the export.", "findings": [
            {"severity": "high", "test": "test_r02_calculation_note_in_export", "description": "KeyError"}]}))


def qa(cfg_, ctx):
    task = EngineeringTask(task_id=ctx.task_id, workflow_id=ctx.workflow_id, task_type="product_check",
                           description="Product check", assigned_role="qa_test_engineer",
                           input_files=cfg_.product_test_paths)
    return run_qa_agent(task, llm=FakeQAAssessment(),
                        pytest_runner=lambda paths: run_pytest(paths, repo_root=cfg_.product_path),
                        trace_file=ctx.trace_file).model_dump()


def po(cfg_, ctx):
    return {"status": "success", "summary": "R-02", "requirements": [],
            "user_stories": [{"id": "US1", "description": "calculation_note in export", "acceptance_criteria": [],
                              "backlog_value": 90}]}


def test_f_new_red_agent_test_triggers_correction_then_release(f_new, product, tmp_path) -> None:
    llm = FakeLLM(reply(STUB, TEST_PATH, AGENT_TEST),          # round 0: test written, note forgotten
                  reply(WITH_NOTE))                            # round 1: note added, test kept as it is
    feedback_seen: list[str | None] = []

    def implement_step(cfg_, ctx, stories, feedback):
        feedback_seen.append(feedback)
        task = EngineeringTask(task_id=ctx.task_id, workflow_id=ctx.workflow_id, task_type="implementation",
                               description="R-02", assigned_role=ROLE, input_files=[cfg_.brief])
        return run_python_implementer(task, cfg_, stories=stories, feedback=feedback, llm=llm,
                                      trace_file=ctx.trace_file).model_dump()

    state, run_dir = cw.run_customer_workflow(
        f_new, "Reviewer", po=po, implement=implement_step, qa=qa,
        decide=lambda c, x, s: cw.make_decision(c, x, s, "approved", visually_checked=True),
        factory_root=tmp_path / "factory")
    manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    assert [(h["qa_verdict"], h["tests_failed"]) for h in manifest["history"]] == [
        ("changes_requested", 1), ("approved", 0)]
    assert manifest["correction_rounds"] == 1
    assert "test_r02_calculation_note_in_export" in (feedback_seen[1] or "")
    assert manifest["release_status"] == "released"
    # the team test was never touched, the agent test exists
    assert (product / "tests" / "test_export_team.py").read_text(encoding="utf-8") == TEAM_TEST
    assert (product / TEST_PATH).is_file()


@pytest.mark.xfail(strict=True, reason="F-NEW (2dfb558) refuses any existing file, so a correction round that "
                   "resends its own test is rejected")
def test_f_new_correction_round_may_resend_its_own_test(f_new, product, tmp_path) -> None:
    llm = FakeLLM(reply(STUB, TEST_PATH, AGENT_TEST),          # round 0: test written, note forgotten
                  reply(WITH_NOTE, TEST_PATH, AGENT_TEST))     # round 1: note added, test resent
    feedback_seen: list[str | None] = []

    def implement_step(cfg_, ctx, stories, feedback):
        feedback_seen.append(feedback)
        task = EngineeringTask(task_id=ctx.task_id, workflow_id=ctx.workflow_id, task_type="implementation",
                               description="R-02", assigned_role=ROLE, input_files=[cfg_.brief])
        return run_python_implementer(task, cfg_, stories=stories, feedback=feedback, llm=llm,
                                      trace_file=ctx.trace_file).model_dump()

    state, run_dir = cw.run_customer_workflow(
        f_new, "Reviewer", po=po, implement=implement_step, qa=qa,
        decide=lambda c, x, s: cw.make_decision(c, x, s, "approved", visually_checked=True),
        factory_root=tmp_path / "factory")
    manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    assert [(h["qa_verdict"], h["tests_failed"]) for h in manifest["history"]] == [
        ("changes_requested", 1), ("approved", 0)]
    assert manifest["correction_rounds"] == 1
    assert "test_r02_calculation_note_in_export" in (feedback_seen[1] or "")
    assert manifest["release_status"] == "released"
    # the team test was never touched, the agent test exists
    assert (product / "tests" / "test_export_team.py").read_text(encoding="utf-8") == TEAM_TEST
    assert (product / TEST_PATH).is_file()
