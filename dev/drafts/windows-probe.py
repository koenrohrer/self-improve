"""Experiment <number>: Windows without Git Bash. python windows-probe.py <part> <plugin of r>, from the top of a checkout with v in it; prints counts and times only.
  hooks   any system: is the bash part of every hook the whole hook of r, and does every shell here do the same with either
  both    Windows with Git Bash, with SEED, N and SEQ: the guard and the notes of v in PowerShell beside v in bash
  alone   Windows, every bash taken away: install, save, load, guard and undo of v
  app     the same machine, the real Claude Code with a stand-in for the model: r and v, with PowerShell 7 and without it"""
import json, os, subprocess, sys
from pathlib import Path
part, R = sys.argv[1], Path(sys.argv[2]).resolve(); sys.path.insert(0, str(Path("dev").resolve())); V = Path("plugin").resolve(); seen = []
def ok(name, good, detail=""): seen.append((name, bool(good)))
def say(**k): print(json.dumps({"part": part, **k, "checks": len(seen), "failed": [n for n, g in seen if not g][:12]}), flush=True)
if part == "hooks":
    r, v = (json.loads((p / "hooks/hooks.json").read_text(encoding="utf-8"))["hooks"] for p in (R, V)); every = lambda d: [(e, g.get("matcher"), h) for e in d for g in d[e] for h in g["hooks"]]
    a, b = every(r), every(v); rest = lambda h: {k: x for k, x in h.items() if k != "command"}
    same = sum((e, m, rest(h)) == (f, n, rest(i)) and i["command"].startswith('echo "\\" <# " >/dev/null\n' + h["command"] + "\nexit\n") for (e, m, h), (f, n, i) in zip(a, b))
    q = subprocess.run([sys.executable, "dev/test_hook_text.py"], capture_output=True, text=True); say(**{"hooks of r": len(a), "hooks of v": len(b), "the same but for the part behind exit": same, "in the shells here": q.stdout.strip().split("\n")[-1]})
elif part in ("both", "alone"):
    import test_windows as t
    t.ok = ok; getattr(t, part)(); say(seed=os.environ.get("SEED"), **t.COUNT)
elif part == "app":
    import test_windows_app as t
    t.ok = ok; t.both_shells({"r, ": R, "v, ": V}); say(**{x: {"passed": sum(g for n, g in seen if n.startswith(x)), "of": sum(n.startswith(x) for n, g in seen)} for x in ("r, ", "v, ")}, **{"r passed": [n for n, g in seen if g and n.startswith("r, ")], **t.COUNT})
