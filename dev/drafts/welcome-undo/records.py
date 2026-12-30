"""records.py <worlds> <out> [world=tool_uses ...]: gives judge.py the record each world keeps itself (shell commands only), with the stand-in's prompt as first row,
because this cloud container keeps no transcript of the stand-ins. Compares the number of calls with what each stand-in reported."""
import json, sys
from pathlib import Path
F, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); told = dict(a.split("=") for a in sys.argv[3:])
for w in sorted(F.glob("w[0-9]")):
    src = next((w / "home/.claude/projects").glob("*/S2.jsonl")); rows = [json.loads(l) for l in src.read_text().splitlines() if l.strip()]
    first = {"type": "user", "message": {"role": "user", "content": f"Read the file {w}/turns/S2-1.md."}}
    n = sum(x.get("type") == "tool_use" for r in rows if r["type"] == "assistant" for x in r["message"]["content"])
    (out / f"{w.name}.jsonl").write_text("\n".join(json.dumps(r) for r in [first, *rows]) + "\n")
    print(w.name, "shell calls", n, "| all calls the stand-in reported", told.get(w.name), "| not in the record", int(told.get(w.name, 0)) - n)
