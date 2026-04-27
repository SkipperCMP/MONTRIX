from __future__ import annotations

from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _read_version() -> str:
    return (ROOT / "VERSION").read_text(encoding="utf-8").strip()


def _read_pyproject_version() -> str:
    pyproject_text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    match = re.search(r"^version = ['\\\"]([^'\\\"]+)['\\\"]", pyproject_text, re.MULTILINE)
    if match is None:
        return "MISSING"
    return match.group(1)


def _read_ssot_header() -> str:
    text = (ROOT / "docs" / "SSOT.md").read_text(encoding="utf-8").splitlines()
    return text[0].strip() if text else "MISSING"


def _read_ssot_stage() -> str:
    text = (ROOT / "docs" / "SSOT.md").read_text(encoding="utf-8")
    match = re.search(r"- Активная стадия:\s*(.+)", text)
    if match is None:
        return "MISSING"
    return match.group(1).strip()


def pytest_terminal_summary(terminalreporter, exitstatus, config) -> None:
    terminalreporter.ensure_newline()
    terminalreporter.section("MONTRIX test evidence summary", sep="=")
    terminalreporter.write_line(f"VERSION={_read_version()}")
    terminalreporter.write_line(f"PYPROJECT_VERSION={_read_pyproject_version()}")
    terminalreporter.write_line(f"SSOT_HEADER={_read_ssot_header()}")
    terminalreporter.write_line(f"SSOT_STAGE={_read_ssot_stage()}")