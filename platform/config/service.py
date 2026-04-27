"""Environment loading helpers for MONTRIX."""

from __future__ import annotations

import os
from pathlib import Path


_LOADED_ENV_FILES: set[Path] = set()


def _candidate_env_files(path: str | Path | None = None) -> tuple[Path, ...]:
    if path is not None:
        return (Path(path).expanduser().resolve(),)

    cwd_candidate = (Path.cwd() / ".env").resolve()
    repo_candidate = (Path(__file__).resolve().parents[2] / ".env").resolve()

    if cwd_candidate == repo_candidate:
        return (repo_candidate,)
    return (cwd_candidate, repo_candidate)


def load_local_env(path: str | Path | None = None) -> Path | None:
    """Load MONTRIX local .env without overriding already-exported environment variables."""

    for candidate in _candidate_env_files(path):
        if not candidate.is_file():
            continue

        if candidate in _LOADED_ENV_FILES:
            return candidate

        for raw_line in candidate.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue

            name, value = line.split("=", 1)
            name = name.strip()
            value = value.strip()

            if not name:
                continue

            if value and len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
                value = value[1:-1]

            os.environ.setdefault(name, value)

        _LOADED_ENV_FILES.add(candidate)
        return candidate

    return None