#!/usr/bin/env python3
"""recorder.py <world> <exit code>, on stdin the text of a shell that is ending: writes the command and whether it worked into the made-up home of that world, in the
form in which Claude Code keeps its own records; the plugin's script (try.sh) reads it there. Started by the file `rec` of a world (world.py), which a session's
command begins with. The record of the session itself, in the real home folder, is not opened."""
import json, re, shlex, sys, uuid
from pathlib import Path


def command(shell, root):
    """Claude Code runs a command as `... && eval '<command>' < /dev/null && pwd -P >| <file>`: the command itself, without the line that starts the record."""
    m = re.search(r" && eval (.*?)(?: (?:\\?< ?/dev/null))? && pwd -P >\|? ?\S+\s*$", shell, re.S)
    words = shlex.split(m[1]) if m else []
    if len(words) != 1: raise ValueError("not the form that is known")
    return re.sub(r"^\s*(?:\.|source)\s+[\"']?" + re.escape(f"{root}/rec") + r"[\"']?[ \t]*(?:;|&&)?\s*", "", words[0])


def main():
    root = Path(sys.argv[1]); shell = sys.stdin.read()
    try: text = command(shell, root)
    except ValueError: (root / "unreadable").open("a").write(shell[-2000:] + "\n====\n"); return
    f = root / "home/.claude/projects/-w/w.jsonl"; f.parent.mkdir(parents=True, exist_ok=True); use = f"toolu_{uuid.uuid4().hex}"; common = {"parentUuid": None, "isSidechain": False}
    rows = [{**common, "type": "assistant", "message": {"role": "assistant", "content": [{"type": "tool_use", "id": use, "name": "Bash", "input": {"command": text}}]}, "sessionId": "w"},
            {**common, "type": "user", "message": {"role": "user", "content": [{"tool_use_id": use, "type": "tool_result", "content": "(not kept)", "is_error": sys.argv[2] != "0"}]}, "sessionId": "w"}]
    with f.open("a", encoding="utf-8") as o: o.write("".join(json.dumps(r, separators=(",", ":"), ensure_ascii=False) + "\n" for r in rows))


if __name__ == "__main__":
    main()
