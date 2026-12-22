"""How long the prompt hook takes in PowerShell for a short and for a 500 KB request; times and sizes only."""
import json, os, statistics, sys, tempfile, time
from pathlib import Path
sys.path.insert(0, "dev"); import test_windows as t
text = t.HOOKS["UserPromptSubmit"][0]["hooks"][0]["command"]
log = '2026-12-09 12:00:01 ERROR "something" failed in module x, path C:\\Users\\x\n'
kinds = {"short": "run the tests", "a log": log * 7000, "one word": "x" * 500000, "JSON with the names of our fields": json.dumps({"cwd": "/a", "session_id": "b"}) * 14000}
with tempfile.TemporaryDirectory() as d:
    h = Path(d).resolve(); (h / ".claude/self-improve").mkdir(parents=True); (h / ".claude/self-improve/settings.md").write_text(f"mode: auto\nno_save: {h.as_posix()}/off\n"); e = t.env_for(h, t.PLUGIN)
    for sh in t.SHELLS:
        took = {k: [] for k in kinds}; good = True
        for n in range(12):
            for k, p in kinds.items():
                for front in ((True, False)[n % 2],):      # our fields before the request, or behind it
                    f = {"session_id": "s-1", "cwd": str(h)}; data = {**f, "prompt": p} if front else {"prompt": p, **f}
                    s = time.time(); rc, out, err = t.hook(sh, text, data, e, h)
                    if n > 1: took[k].append(time.time() - s)
                    good &= rc == 0 and not err and len(out) > 50
        off = t.hook(sh, text, {"prompt": kinds["JSON with the names of our fields"], "session_id": "s-1", "cwd": str(h / "off")}, e, h)[1]
        print(json.dumps({"PowerShell": sh, "answered each time": bool(good), "the right folder behind a long request": "switched off for this repo" in off, **{k: {"KB": len(json.dumps(kinds[k])) // 1000, "median ms": round(1000 * statistics.median(v)), "longest ms": round(1000 * max(v))} for k, v in took.items()}}), flush=True)
