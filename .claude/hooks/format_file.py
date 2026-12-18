"""Claude Code hook (PostToolUse on Edit|Write).

Claude Code sends JSON describing the tool call on stdin; we format the Python file it just touched
with Ruff from the project venv, so AI-written code always matches the project style.
Any failure is swallowed: a formatting hiccup must never block the agent.
"""

import json
import os
import subprocess
import sys
from pathlib import Path


def main() -> None:
    try:
        file = json.load(sys.stdin).get("tool_input", {}).get("file_path")
        if not file or not file.endswith(".py"):
            return
        project = Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path(__file__).resolve().parents[2])
        for ruff in (project / ".venv" / "Scripts" / "ruff.exe", project / ".venv" / "bin" / "ruff"):
            if ruff.exists():
                subprocess.run(
                    [str(ruff), "format", "--quiet", file],
                    cwd=project,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    timeout=30,
                )
                return
    except Exception:
        pass


if __name__ == "__main__":
    main()
