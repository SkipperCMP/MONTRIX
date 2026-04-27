from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def test_pytest_conftest_exists() -> None:
    assert (ROOT / "tests" / "conftest.py").is_file()


def test_pytest_conftest_contains_montrix_evidence_summary() -> None:
    text = (ROOT / "tests" / "conftest.py").read_text(encoding="utf-8")

    assert "pytest_terminal_summary" in text
    assert "MONTRIX test evidence summary" in text
    assert "VERSION=" in text
    assert "PYPROJECT_VERSION=" in text
    assert "SSOT_HEADER=" in text
    assert "SSOT_STAGE=" in text