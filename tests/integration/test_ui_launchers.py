from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def test_root_package_json_exists() -> None:
    assert (ROOT / "package.json").is_file()


def test_dev_ui_ps1_exists() -> None:
    assert (ROOT / "scripts" / "dev_ui.ps1").is_file()


def test_dev_ui_cmd_exists() -> None:
    assert (ROOT / "scripts" / "dev_ui.cmd").is_file()


def test_dev_ui_ps1_contains_expected_launch_contract() -> None:
    text = (ROOT / "scripts" / "dev_ui.ps1").read_text(encoding="utf-8")

    assert "ui\\frontend" in text or "ui/frontend" in text
    assert "npm run dev -- --host 127.0.0.1" in text
    assert "http://127.0.0.1:5173/" in text


def test_dev_ui_cmd_contains_expected_launch_contract() -> None:
    text = (ROOT / "scripts" / "dev_ui.cmd").read_text(encoding="utf-8")

    assert "ui\\frontend" in text or "ui/frontend" in text
    assert "npm run dev -- --host 127.0.0.1" in text
    assert "http://127.0.0.1:5173/" in text


def test_root_package_json_contains_frontend_scripts_contract() -> None:
    text = (ROOT / "package.json").read_text(encoding="utf-8")

    assert '"dev"' in text
    assert '"build"' in text
    assert '"preview"' in text


def test_root_package_json_contains_root_dev_contract() -> None:
    text = (ROOT / "package.json").read_text(encoding="utf-8")

    assert "npm --prefix ui/frontend run dev -- --host 127.0.0.1" in text
    assert "--host 127.0.0.1" in text


def test_root_package_json_contains_root_build_contract() -> None:
    text = (ROOT / "package.json").read_text(encoding="utf-8")

    assert "npm --prefix ui/frontend run build" in text


def test_root_package_json_contains_root_preview_contract() -> None:
    text = (ROOT / "package.json").read_text(encoding="utf-8")

    assert "npm --prefix ui/frontend run preview" in text