from __future__ import annotations

import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TEXT_SUFFIXES = {".md", ".py", ".toml", ".json", ".csv", ".txt", ".tex", ".svg", ".yml", ".yaml"}
PATTERNS = [
    ("windows_private_path", re.compile(r"[A-Z]:\\", re.IGNORECASE)),
    ("api" + "_key", re.compile("api" + r"[_-]?key", re.IGNORECASE)),
    ("tele" + "gram", re.compile("tele" + "gram", re.IGNORECASE)),
    ("codex" + "_workbench", re.compile("codex" + "_workbench", re.IGNORECASE)),
    ("chat_history", re.compile("chat " + "history", re.IGNORECASE)),
    ("rollout", re.compile("roll" + "out-", re.IGNORECASE)),
]


def iter_files() -> list[Path]:
    skipped = {".git", "__pycache__", ".venv", "venv"}
    files: list[Path] = []
    for path in ROOT.rglob("*"):
        if any(part in skipped for part in path.parts):
            continue
        if path.is_file() and path.suffix.lower() in TEXT_SUFFIXES:
            files.append(path)
    return files


def main() -> int:
    hits: list[str] = []
    for path in iter_files():
        text = path.read_text(encoding="utf-8", errors="replace")
        for name, pattern in PATTERNS:
            if pattern.search(text):
                hits.append(f"{path.relative_to(ROOT)}: {name}")
    if hits:
        print("Leak scan failed:")
        for hit in hits:
            print(f"- {hit}")
        return 1
    print("Leak scan passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
