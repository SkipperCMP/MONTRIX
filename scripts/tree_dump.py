from __future__ import annotations

import argparse
from pathlib import Path

DEFAULT_EXCLUDE = {
    ".git",
    "__pycache__",
    ".venv",
    "venv",
    "node_modules",
    "dist",
    ".idea",
    ".vscode",
    "build",
}


def iter_entries(path: Path, exclude: set[str]) -> list[Path]:
    return sorted(
        [entry for entry in path.iterdir() if entry.name not in exclude],
        key=lambda item: (item.is_file(), item.name.lower()),
    )


def walk(path: Path, exclude: set[str], prefix: str = "", depth: int | None = None) -> list[str]:
    if depth is not None and depth < 0:
        return []

    lines: list[str] = []
    entries = iter_entries(path, exclude)
    for index, entry in enumerate(entries):
        is_last = index == len(entries) - 1
        branch = "└── " if is_last else "├── "
        suffix = "/" if entry.is_dir() else ""
        lines.append(prefix + branch + entry.name + suffix)
        if entry.is_dir():
            extension = "    " if is_last else "│   "
            next_depth = None if depth is None else depth - 1
            lines.extend(walk(entry, exclude, prefix + extension, next_depth))
    return lines


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate MONTRIX project tree dump")
    parser.add_argument("root", nargs="?", default=".", help="Project root directory")
    parser.add_argument("--output", default="project_tree.txt", help="Output file path")
    parser.add_argument("--max-depth", type=int, default=None, help="Optional max traversal depth")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if not root.exists() or not root.is_dir():
        raise SystemExit(f"Root directory does not exist or is not a directory: {root}")

    lines = [root.name + "/"] + walk(root, DEFAULT_EXCLUDE, depth=args.max_depth)
    output_path = Path(args.output)
    if not output_path.is_absolute():
        output_path = root / output_path
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"[OK] Tree written: {output_path}")


if __name__ == "__main__":
    main()
