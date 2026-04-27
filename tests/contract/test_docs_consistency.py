from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def test_readme_mentions_montrix() -> None:
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "MONTRIX" in text


def test_ssot_mentions_binance_and_russian_ui() -> None:
    text = (ROOT / "docs" / "SSOT.md").read_text(encoding="utf-8")

    assert "Binance" in text
    assert "русский" in text


def test_roadmap_mentions_one_real_strategy_first() -> None:
    text = (ROOT / "docs" / "PRODUCT_ROADMAP.md").read_text(encoding="utf-8")

    assert "One real strategy first" in text


def test_real_execution_mentions_first_strategy() -> None:
    text = (ROOT / "docs" / "REAL_EXECUTION.md").read_text(encoding="utf-8")

    assert "Rocket + 2 Anchors" in text


def test_ui_contract_mentions_terminal_direction() -> None:
    text = (ROOT / "docs" / "UI_CONTRACT.md").read_text(encoding="utf-8")

    assert "terminal" in text.lower()