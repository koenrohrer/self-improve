#!/usr/bin/env python3
"""agent.py <folder>: writes stand-in-recorded.md there: the agent type `stand-in` of this repo, word for word, with recorder.py behind each of its tool calls."""
import re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
TOP = next(p for p in HERE.parents if (p / ".claude/agents/stand-in.md").exists())


def text():
    t = (TOP / ".claude/agents/stand-in.md").read_text(); call = f"python3 -I '{HERE / 'recorder.py'}'"
    hooks = "hooks:\n" + "".join(f'  {e}:\n    - matcher: "Bash|Read"\n      hooks:\n        - type: command\n          command: "{call}"\n' for e in ("PostToolUse", "PostToolUseFailure"))
    t = t.replace("name: stand-in\n", "name: stand-in-recorded\n", 1)
    return re.sub(r"(?m)^(tools: .*\n)", lambda m: m[1] + hooks, t, count=1)


if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit(__doc__)
    d = Path(sys.argv[1]); d.mkdir(parents=True, exist_ok=True); (d / "stand-in-recorded.md").write_text(text()); print(d / "stand-in-recorded.md")
