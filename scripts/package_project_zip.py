from __future__ import annotations

import argparse
import fnmatch
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

DEFAULT_EXCLUDE_DIRS = {
    '.git',
    '.hg',
    '.svn',
    '.idea',
    '.vscode',
    '.venv',
    'venv',
    'env',
    '__pycache__',
    'node_modules',
    'dist',
    'build',
    '.mypy_cache',
    '.ruff_cache',
    '.tox',
    '.nox',
    '.cache',
    '.pytest_cache',
}

DEFAULT_EXCLUDE_FILES = {
    '.DS_Store',
    'Thumbs.db',
    '.env',
}

DEFAULT_EXCLUDE_GLOBS = [
    '*.pyc',
    '*.pyo',
    '*.log',
    '*.tmp',
    '*.swp',
    '*.zip',
]

DEFAULT_EXCLUDE_RELATIVE_PREFIXES = [
    'runtime_data/cache/',
    'runtime_data/events/',
    'runtime_data/logs/',
    'runtime_data/replays/',
    'runtime_data/snapshots/',
    '.pytest_cache/',
    'build/',
    'dist/',
]


def sanitize_version(raw: str) -> str:
    cleaned = re.sub(r'[^A-Za-z0-9._-]+', '-', raw.strip())
    cleaned = cleaned.strip('-._')
    if not cleaned:
        raise ValueError('VERSION is empty after sanitization')
    return cleaned


def read_version(project_root: Path) -> str:
    version_path = project_root / 'VERSION'
    if not version_path.is_file():
        raise FileNotFoundError(f'VERSION file not found: {version_path}')
    return sanitize_version(version_path.read_text(encoding='utf-8').strip())


def should_skip(project_root: Path, path: Path, archive_name: str) -> bool:
    rel = path.relative_to(project_root)
    rel_posix = rel.as_posix()
    parts = rel.parts

    if rel_posix == archive_name:
        return True

    if any(part in DEFAULT_EXCLUDE_DIRS for part in parts[:-1]):
        return True

    if path.is_dir() and path.name in DEFAULT_EXCLUDE_DIRS:
        return True

    if path.name in DEFAULT_EXCLUDE_FILES:
        return True

    if any(rel_posix.startswith(prefix) for prefix in DEFAULT_EXCLUDE_RELATIVE_PREFIXES):
        return True

    for pattern in DEFAULT_EXCLUDE_GLOBS:
        if fnmatch.fnmatch(path.name, pattern) or fnmatch.fnmatch(rel_posix, pattern):
            return True

    return False


def build_archive(project_root: Path, output_path: Path) -> list[str]:
    added: list[str] = []

    with ZipFile(output_path, 'w', compression=ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(project_root.rglob('*')):
            if path.is_dir():
                continue
            if should_skip(project_root, path, output_path.name):
                continue

            arcname = path.relative_to(project_root)
            archive.write(path, arcname)
            added.append(arcname.as_posix())

    return added


def main() -> int:
    parser = argparse.ArgumentParser(
        description='Package the project into a clean zip archive placed in the project root.'
    )
    parser.add_argument(
        '--project-root',
        default=Path(__file__).resolve().parents[1],
        type=Path,
        help='Path to the project root. Defaults to the repository root.',
    )
    parser.add_argument(
        '--prefix',
        default=None,
        help='Optional archive name prefix. Defaults to the project directory name.',
    )
    args = parser.parse_args()

    project_root = args.project_root.resolve()
    if not project_root.is_dir():
        raise NotADirectoryError(f'Project root is not a directory: {project_root}')

    version = read_version(project_root)
    prefix = args.prefix or project_root.name
    archive_name = f'{prefix}-{version}.zip'
    output_path = project_root / archive_name

    if output_path.exists():
        output_path.unlink()

    added_files = build_archive(project_root, output_path)

    print(f'Archive created: {output_path}')
    print(f'Files added: {len(added_files)}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
