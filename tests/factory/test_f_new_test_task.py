from __future__ import annotations

from pathlib import Path

import pytest

from src.agents.backend_api_engineer import write_new_test_file
from src.factory.project import ProjectConfig


def _make_cfg(tmp_path: Path, *, allowed_test_paths: list[str] | None = None) -> ProjectConfig:
    product_dir = tmp_path / "client-02-quotation"
    (product_dir / "quotation").mkdir(parents=True, exist_ok=True)
    (product_dir / "tests").mkdir(parents=True, exist_ok=True)
    (product_dir / "quotation" / "export.py").write_text("def quote_to_json(q):\n    return '{}'\n", encoding="utf-8")
    (product_dir / "tests" / "test_existing.py").write_text("def test_existing():\n    assert True\n", encoding="utf-8")

    brief_path = tmp_path / "brief.md"
    brief_path.write_text("# Brief\n", encoding="utf-8")

    return ProjectConfig(
        project_id="quotation-02-r02-fnew",
        customer="HansePack",
        product_repo="https://example.com/client-02-quotation",
        product_path=product_dir,
        task_id="R-02",
        brief=str(brief_path),
        implementer="python_module",
        target_file="quotation/export.py",
        allowed_write_paths=["quotation/"],
        allowed_test_paths=allowed_test_paths if allowed_test_paths is not None else ["tests/"],
        product_test_paths=["tests"],
        runs_dir="runs/test-f-new",
        max_correction_rounds=2,
        reuse_po_output=False,
    )


def test_f_new_writes_new_test_file_under_allowed_test_paths(tmp_path: Path) -> None:
    cfg = _make_cfg(tmp_path, allowed_test_paths=["tests/"])
    test_code = "def test_calculation_note():\n    assert 'Net amounts' in 'Net amounts; shipping shown separately.'\n"

    rel_path, digest = write_new_test_file(cfg, "tests/test_new_example.py", test_code)

    target = tmp_path / "client-02-quotation" / "tests" / "test_new_example.py"
    assert rel_path == "tests/test_new_example.py"
    assert target.is_file()
    assert len(digest) == 64
    assert "test_calculation_note" in target.read_text(encoding="utf-8")


def test_f_new_refuses_to_overwrite_existing_test_file(tmp_path: Path) -> None:
    cfg = _make_cfg(tmp_path, allowed_test_paths=["tests/"])
    existing = tmp_path / "client-02-quotation" / "tests" / "test_existing.py"
    original_content = existing.read_text(encoding="utf-8")

    with pytest.raises(FileExistsError):
        write_new_test_file(cfg, "tests/test_existing.py", "def test_existing():\n    assert False\n")

    assert existing.read_text(encoding="utf-8") == original_content


def test_f_new_rejects_paths_outside_allowed_test_paths(tmp_path: Path) -> None:
    cfg = _make_cfg(tmp_path, allowed_test_paths=["tests/"])

    with pytest.raises(PermissionError):
        write_new_test_file(cfg, "quotation/test_sneaky.py", "def test_x():\n    assert True\n")

    with pytest.raises(PermissionError):
        write_new_test_file(cfg, "../outside_test.py", "def test_x():\n    assert True\n")