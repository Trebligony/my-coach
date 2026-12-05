"""PreToolUse hook: stop Claude Code from reading .env (secrets).

Claude Code sends the tool call as JSON on stdin. If the Read targets a path
containing ".env" (but not ".env.example"), we print a reason to stderr and
exit with code 2, which blocks the call and shows the reason to Claude.
Any other exit code 0 lets the call through.
"""
from __future__ import annotations

import json
import sys


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0  # not a tool call we understand: don't block

    file_path = str(payload.get("tool_input", {}).get("file_path", ""))
    if ".env" in file_path and ".env.example" not in file_path:
        print(
            f"Blocked: reading '{file_path}' is not allowed. .env holds secrets. "
            "Use .env.example to see which settings exist.",
            file=sys.stderr,
        )
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
