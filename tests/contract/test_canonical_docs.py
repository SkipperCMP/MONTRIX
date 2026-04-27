from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]

CANONICAL_FILES = [
    "README.md",
    "docs/SSOT.md",
    "docs/PRODUCT_VISION.md",
    "docs/INVARIANTS.md",
    "docs/GOVERNANCE.md",
    "docs/ARCHITECTURE.md",
    "docs/PRODUCT_ROADMAP.md",
    "docs/BINANCE_FIRST.md",
    "docs/REAL_EXECUTION.md",
    "docs/INTELLIGENCE_FRAMEWORK.md",
    "docs/UI_CONTRACT.md",
    "docs/OBSERVABILITY_AND_DIAGNOSTICS.md",
    "docs/STRATEGY_CATALOG.md",
]


def test_all_canonical_documents_exist() -> None:
    missing = [path for path in CANONICAL_FILES if not (ROOT / path).is_file()]
    assert not missing, f"Отсутствуют канонические документы: {missing}"


def test_canonical_document_count_is_13() -> None:
    existing = [path for path in CANONICAL_FILES if (ROOT / path).is_file()]
    assert len(existing) == 13


def test_canonical_markdown_code_fences_are_balanced() -> None:
    broken = []
    for path in CANONICAL_FILES:
        text = (ROOT / path).read_text(encoding="utf-8")
        if text.count("```") % 2 != 0:
            broken.append(path)

    assert not broken, f"Незакрытые markdown code fences в канонических документах: {broken}"


def test_readme_is_montrix_readme() -> None:
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "MONTRIX" in text


def test_ssot_mentions_current_stage() -> None:
    text = (ROOT / "docs" / "SSOT.md").read_text(encoding="utf-8")
    assert "0.2.x" in text
    assert "Execution & Risk Foundation" in text
    assert "0.3.x — Operator Cockpit Foundation" in text
    assert "0.4.x — Intelligence & Signal Foundation" in text
    assert "Stage Transition to Intelligence & Signal Foundation v1" in text
    assert "stage transition to intelligence signal foundation v1" in text
    assert "0.3.x Closure Verdict" in text