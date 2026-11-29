"""Claude Code PostToolUse hook: run ruff on a Python file after edits.

Reads the hook payload (JSON) from stdin, and when the edited file is a
Python file inside the project:

1. ``ruff format`` formats it.
2. ``ruff check --fix`` applies the automatic fixes.
3. ``ruff check`` reports what is left.

If findings remain, they are written to stderr and the script exits
with code 2, which Claude Code feeds back to the agent so it fixes them
straight away. Any other problem (bad payload, ruff missing) exits 0 so
the hook never blocks unrelated work.

Unused imports (F401) are neither removed nor reported here: an agent
often adds an import in one edit and the code that uses it in the
next, and auto-removing it in between breaks that second edit. The
git pre-commit hook still catches imports that are really unused.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PYTHON_SUFFIXES = {".py", ".pyi"}


def edited_file(payload: dict[str, object]) -> Path | None:
    """Return the edited Python file from the hook payload, if any."""
    tool_input = payload.get("tool_input")
    if not isinstance(tool_input, dict):
        return None
    file_path = tool_input.get("file_path")
    if not isinstance(file_path, str):
        return None

    path = Path(file_path).resolve()
    if path.suffix not in PYTHON_SUFFIXES or not path.is_file():
        return None
    if not path.is_relative_to(PROJECT_ROOT):
        return None
    return path


def ruff(*args: str) -> subprocess.CompletedProcess[str]:
    """Run ruff from the project environment with the project config."""
    return subprocess.run(
        [sys.executable, "-m", "ruff", *args],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def main() -> int:
    """Format and lint the edited file; return the hook exit code."""
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    path = edited_file(payload)
    if path is None:
        return 0

    target = str(path)
    ruff("format", "--quiet", target)
    ruff("check", "--fix", "--unfixable", "F401", "--quiet", target)
    result = ruff(
        "check", "--ignore", "F401", "--output-format", "concise", target
    )
    if result.returncode == 0:
        return 0

    sys.stderr.write(
        "ruff found problems it could not fix automatically. "
        "Fix them (no noqa comments):\n" + result.stdout + result.stderr
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
