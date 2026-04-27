from __future__ import annotations

from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[2]


def test_version_file_exists() -> None:
    assert (ROOT / "VERSION").is_file()


def test_pyproject_exists() -> None:
    assert (ROOT / "pyproject.toml").is_file()


def test_ssot_exists() -> None:
    assert (ROOT / "docs" / "SSOT.md").is_file()


def test_version_matches_pyproject() -> None:
    version_text = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    pyproject_text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")

    match = re.search(r"^version = ['\\\"]([^'\\\"]+)['\\\"]", pyproject_text, re.MULTILINE)
    assert match is not None, "Не найдена строка version в pyproject.toml"

    pyproject_version = match.group(1)
    assert version_text == pyproject_version


def test_ssot_header_mentions_same_version() -> None:
    version_text = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    ssot_text = (ROOT / "docs" / "SSOT.md").read_text(encoding="utf-8")

    assert f"# SSOT — MONTRIX v{version_text}" in ssot_text


def test_ssot_mentions_current_version_in_history_or_body() -> None:
    version_text = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    ssot_text = (ROOT / "docs" / "SSOT.md").read_text(encoding="utf-8")

    assert f"`v{version_text}`" in ssot_text or f"v{version_text}" in ssot_text