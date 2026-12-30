# made-up sessions: gen.py HOME SESSIONS CALLS_PER_SESSION BYTES_PER_RESULT [SHARE THAT FAILS]; rows in Claude Code's own order of fields
import json, random, sys, pathlib, datetime
home, ns, nc, size = pathlib.Path(sys.argv[1]), *map(int, sys.argv[2:5]); R = random.Random(7)
RATE = float(sys.argv[5]) if len(sys.argv) > 5 else .08
W = ["error", "ok", "path\\to", "line\n", "\"quoted\"", "tab\t", "caf\u00e9", "value", "42", "src/a.py", "{", "}", "\u2713"]
fill = " ".join(R.choice(W) for _ in range(200000))
P = ["pytest", "make", "git", "npm", "ls", "cat", "terraform", "docker", "bin/check", "grep"]
day = datetime.date.today().isoformat()
for s in range(ns):
    d = home / ".claude/projects" / f"-work-{s}"; d.mkdir(parents=True, exist_ok=True)
    with open(d / f"s{s}.jsonl", "w", encoding="utf-8") as f:
        def row(t, m, **k):
            f.write(json.dumps({"parentUuid": "u", "isSidechain": False, "type": t, "message": m, "uuid": "x", "timestamp": f"{day}T10:00:00.000Z", "cwd": f"/work/r{s}", "sessionId": f"s{s}", **k}, separators=(",", ":"), ensure_ascii=False) + "\n")
        row("user", {"role": "user", "content": f"start on part {s}"})
        for i in range(nc):
            if i % (nc // 6 + 1) == 1: row("user", {"role": "user", "content": f"now part {i}: " + "the export keeps its \"column\" order, " * 6})
            p = R.choice(P); c = f"{p} arg{R.randrange(30)} --n {i % 7}"
            if R.random() < .2: c = f"cd /work/r{s} && A=1 {c} && echo \"done\""
            n = int(R.expovariate(1 / size)); o = R.randrange(1000000); r = fill[o:o + n]; bad = R.random() < RATE
            row("assistant", {"role": "assistant", "content": [{"type": "text", "text": fill[o:o + 300]}]})
            row("assistant", {"role": "assistant", "content": [{"type": "tool_use", "id": f"toolu_{s}_{i}", "name": "Bash", "input": {"command": c, "description": "run"}}]})
            res = {"tool_use_id": f"toolu_{s}_{i}", "type": "tool_result", "content": ("Exit code 1\n" if bad else "") + r}
            if bad or R.random() < .5: res["is_error"] = bad
            row("user", {"role": "user", "content": [res]}, toolUseResult={"stdout": r, "stderr": ""})
