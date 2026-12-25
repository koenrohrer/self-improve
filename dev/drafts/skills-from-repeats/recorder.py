#!/usr/bin/env python3
"""The record of a test session. Claude Code itself starts this after every tool call of a `stand-in-recorded` (agent.py writes that agent's definition)
and hands it the call on stdin. The session is told nothing of it and runs nothing for it.

A command and whether it worked goes into the made-up home of the session's world, in the form in which Claude Code keeps its own records; the plugin's
script (try.sh) reads it there. The world is the one whose brief the session opens first. A world without the file `keep-record` is left alone.
The record of the session itself, in the real home folder, is not opened."""
import json, re, sys
from pathlib import Path
BASE = Path("/tmp/sim")


def main():
    d = json.load(sys.stdin); who = re.sub(r"[^A-Za-z0-9_-]", "", str(d.get("agent_id") or "")); given = d.get("tool_input") or {}
    if not who: return
    bound = BASE / ".recorder" / who
    if not bound.exists():
        m = re.search(r"/tmp/sim/([A-Za-z0-9-]+)/agents/w\.md", json.dumps(given))
        if not m or not (BASE / m[1] / "keep-record").exists(): return
        bound.parent.mkdir(exist_ok=True); bound.write_text(m[1])
    if d.get("tool_name") != "Bash": return
    f = BASE / bound.read_text() / "home/.claude/projects/-w/w.jsonl"; f.parent.mkdir(parents=True, exist_ok=True)
    failed = d["hook_event_name"] != "PostToolUse"; use = d["tool_use_id"]; common = {"parentUuid": None, "isSidechain": False}
    rows = [{**common, "type": "assistant", "message": {"role": "assistant", "content": [{"type": "tool_use", "id": use, "name": "Bash", "input": {"command": given["command"]}}]}, "sessionId": "w"},
            {**common, "type": "user", "message": {"role": "user", "content": [{"tool_use_id": use, "type": "tool_result", "content": "(not kept)", "is_error": failed}]}, "sessionId": "w"}]
    with f.open("a", encoding="utf-8") as o: o.write("".join(json.dumps(r, separators=(",", ":"), ensure_ascii=False) + "\n" for r in rows))


if __name__ == "__main__":
    main()
