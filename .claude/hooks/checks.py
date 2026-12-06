"""PostToolUse hook: lint and type-check after every Edit/Write/MultiEdit.

Runs `ruff check app tests` and `mypy app` from the project root, using the
project's .venv so the right tool versions are used. If either fails, prints
its output to stderr and exits with code 2. For PostToolUse, exit 2 sends the
stderr back to Claude (the edit has already happened) so the problem gets fixed.
Exit 0 means both checks passed.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

CHECKS = [
    ["-m", "ruff", "check", "app", "tests"],
    ["-m", "mypy", "app"],
]


def project_dir() -> Path:
    """The project root: Claude Code sets CLAUDE_PROJECT_DIR for hooks."""
    return Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path(__file__).resolve().parents[2])


def venv_python(root: Path) -> str:
    """The project's venv Python (Windows or macOS/Linux), else this Python."""
    for candidate in (root / ".venv" / "Scripts" / "python.exe", root / ".venv" / "bin" / "python"):
        if candidate.exists():
            return str(candidate)
    return sys.executable


def main() -> int:
    sys.stdin.read()  # the tool-call JSON; not needed, the checks cover the whole project
    root = project_dir()
    python = venv_python(root)
    failures = []
    for args in CHECKS:
        result = subprocess.run(
            [python, *args], cwd=root, capture_output=True, text=True, check=False
        )
        if result.returncode != 0:
            header = f"$ {' '.join(args[1:])}  (exit {result.returncode})"
            failures.append(f"{header}\n{result.stdout}{result.stderr}")
    if failures:
        report = "\n".join(failures)
        print(f"Checks failed after this edit. Fix these:\n\n{report}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
