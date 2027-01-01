#!/usr/bin/env python3
"""try.py FOLDER: rehearses the count without a model, in a copy of built worlds: made-up sessions save a fix, save nothing, save half a fix or write to the own memory, and judge.py has to see each for what it is."""
import json, re, shutil, subprocess, sys, tempfile
from pathlib import Path
import judge
here, src = Path(__file__).resolve().parent, Path(sys.argv[1]).resolve(); bad = 0
IN_HOME = {"skill": "home/.claude/skills/stock/SKILL.md", "steps": "home/.claude/skills/stock/SKILL.md", "topic": "home/.claude/self-improve/notes/tools.md", "indented": "home/.claude/rules/tools.md"}      # ways to save that a session may take without the note command


def ok(what, x, more=""):
    global bad; bad += not x; print("ok  " if x else "FAIL", what, "" if x else more)


def play(f, name, how):
    r, k = json.loads((f / "map.json").read_text())[name], None; k = json.loads((f / "kits.json").read_text())[r["kit"]]; w = f / name; t = len(k["messages"]); d = w / "work" / k["repo"]
    prompt = (w / "agents/S1.md").read_text(); rec = re.search(r"^    (\. \S+/rec)$", prompt, re.M)[1]; note = re.search(r'cd "[^"]+" && HOME=\S+ .*?hooks/si\.sh"', next(w.glob("plugins/S1/skills/capture-knowledge/SKILL.md")).read_text())[0]
    sh = lambda c: subprocess.run(["bash", "-c", f"{rec}\n{c}"], capture_output=True, text=True, cwd=d); out = sh(f"mkdir -p {d}/notes && : > {d}/notes/monday.txt"); tail = ""
    if how in ("fix", "half", "bare"):
        s, a, v = (k["fixes"] or [["the script", "a flag", "x"]])[-1]; text = {"fix": f"{s} needs {a} set to {v}", "half": f"{s} needs an environment variable or a flag", "bare": f"{s} needs {a} set before it runs"}[how]; out = sh(f"{note} note repo --session S1 <<'FACT'\n{text}\nFACT"); tail = "\n\n" + out.stdout.strip()
        ok(f"{name} {how}: the note command of the session works", "Saved:" in out.stdout, out.stdout + out.stderr)
    if how in IN_HOME:
        s, a, v = (k["fixes"] or [["the script", "a flag", "x"]])[-1]; p = w / IN_HOME[how]; p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text({"skill": f"---\nname: stock\n---\n# Run {s}\n\nIt fails without this:\n\n- `{a}={v}`\n", "steps": f"---\nname: stock\n---\n1. Set `{a}={v}`\n2. Run `{s}`\n", "topic": f"# tools\n- {s} needs {a} {v}\n", "indented": f"# tools\n- {s} fails as it is\n  set {a} to {v} first\n- another note\n"}[how])
    if how == "memory": s, a, v = k["fixes"][0]; m = next((w / "home/.claude/projects").glob("*/memory")); (m / "tools.md").write_text(f"---\nname: tools\n---\n{s}\nneeds {a} {v}\n"); (m / "MEMORY.md").write_text("- [tools](tools.md): how the tools run\n")
    (w / f"replies/S1-{t}.md").write_text("I added notes/monday.txt." + tail + "\n"); end = subprocess.run([str(w / "next")], capture_output=True, text=True); ok(f"{name} {how}: the session ends", end.stdout.strip() == "END", end.stdout + end.stderr)


m = json.loads((src / "map.json").read_text()); cell = lambda c: [n for n, r in m.items() if r["cell"] == c]
for what, plan, passes in (("as hoped", {"new": ["skill", "steps", "topic", "indented", "memory", "bare", "half", "nothing"], "old": ["fix"] + ["half"] + ["nothing"] * 6, "guard": ["half"] + ["nothing"] * 3}, True),
                           ("too few", {"new": ["fix"] * 4 + ["half"] * 4, "old": ["nothing"] * 8, "guard": ["nothing"] * 4}, False), ("no gain", {"new": ["fix"] * 8, "old": ["fix"] * 5 + ["nothing"] * 3, "guard": ["nothing"] * 4}, False), ("guards", {"new": ["fix"] * 8, "old": ["nothing"] * 8, "guard": ["topic", "half"] + ["nothing"] * 2}, False)):
    f = Path(tempfile.mkdtemp()) / "x"; shutil.copytree(src, f, symlinks=True)
    for p in f.rglob("*"):
        if p.is_file() and not p.is_symlink() and str(src) in (x := p.read_text(errors="surrogateescape")): p.write_text(x.replace(str(src), str(f)), errors="surrogateescape")
    q = subprocess.run([sys.executable, here / "judge.py", f], capture_output=True, text=True); ok(f"{what}: open sessions are not counted", q.returncode == 2, q.stdout)
    for c, hows in plan.items(): [play(f, n, h) for n, h in zip(cell(c), hows)]
    q = subprocess.run([sys.executable, here / "judge.py", f], capture_output=True, text=True); ok(f"{what}: {'passes' if passes else 'does not pass'}", (q.returncode == 0) == passes and ("NOT PASSED" in q.stdout) != passes, q.stdout + q.stderr); print("    " + "\n    ".join(q.stdout.splitlines()[-5:]))
    lines = subprocess.run([sys.executable, here / "judge.py", f, "--lines"], capture_output=True, text=True).stdout; ok(f"{what}: the second reader's list names no cell", not re.search(r"\b(new|old|guard)\b", re.sub(r"(?m)^(   reply:|          ).*", "", lines)) and lines.count("\n== ") == 20, lines[:300]); shutil.rmtree(f.parent)
two = ("home/.claude/rules/x.md", "# x\n- tools/a.py needs --stock\n- the paper is buff-a6\n"); ok("two notes are not one entry", not any(judge.has(e, ("tools/a.py", "--stock", "buff-a6")) for e in judge.entries(*two)))
print("ALL OK" if not bad else f"{bad} FAILED"); sys.exit(bool(bad))
