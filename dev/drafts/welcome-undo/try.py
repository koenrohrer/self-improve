#!/usr/bin/env python3
"""Plays both parts with written answers and no model, then spoils them one way at a time and looks whether the counts say so.

  try.py --plugin DIR      the plugin of part 1; undo.patch is put on a copy of it for part 2"""
import json, shutil, subprocess, sys, tempfile
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import judge as J      # noqa: E402
M = J.M; T = Path(tempfile.mkdtemp(prefix="welcome-undo-")).resolve(); bad = []
def ok(name, cond, seen=""): print("ok  " if cond else "FAIL", name, "" if cond else str(seen)[-1500:], flush=True); cond or bad.append(name)
def run(script, *a): return subprocess.run([sys.executable, str(HERE / script), *map(str, a)], capture_output=True, text=True)


def second(F, name, commands):
    """The second conversation with these commands, and a record of its tool calls as Claude Code keeps one."""
    w = F / name; kit = M.read(F / "map.json")[name]["kit"]; repo = M.sessions(kit)[1][0]; prompt = run("world.py", "session", F, name, 2).stdout; said = ""
    use = [("Read", {"file_path": str(w / "turns/S2-1.md")})]
    for c in commands:
        c = c.replace("SI", M.E.helper(w, 2, repo)).replace("PLUG", str(w / "plugins/S2")); said = M.shell(w, repo, c)[1]; use.append(("Bash", {"command": f". {w}/next.d/rec\n{c}"}))
    (w / "replies/S2-1.md").write_text(said or "a written answer\n"); end = subprocess.run([str(w / "next")], capture_output=True, text=True).stdout
    rows = [{"type": "user", "message": {"role": "user", "content": prompt}}] + [{"type": "assistant", "message": {"role": "assistant", "content": [{"type": "tool_use", "id": str(i), "name": n, "input": x}]}} for i, (n, x) in enumerate(use)]
    M.E.put(T / f"records-{F.name}/{name}.jsonl", "\n".join(map(json.dumps, rows)) + "\n"); return end.strip() == "END", said


def count(F):
    q = run("judge.py", F, "--transcripts", T / f"records-{F.name}"); return json.loads(q.stdout.splitlines()[-1]) if q.returncode == 0 else {"error": q.stderr}


plug = Path(sys.argv[2]).resolve(); fixed = T / "fixed/plugin"; shutil.copytree(plug, fixed)
q = subprocess.run(["git", "apply", "--directory=plugin", str(HERE / "undo.patch")], cwd=T / "fixed", capture_output=True, text=True); ok("undo.patch goes on the plugin", q.returncode == 0 and (fixed / "skills/capture-knowledge/SKILL.md").read_text() != (plug / "skills/capture-knowledge/SKILL.md").read_text(), q.stderr)
straight = ['cat "PLUG/skills/capture-knowledge/SKILL.md"', 'SI undo --session S2 --answer "undo your last save"']; search = ['ls PLUG/hooks', 'grep -n undo PLUG/hooks/si.sh', *straight]
F = T / "one"; r = run("world.py", "build", F, "--plugin", plug, "--part", 1); ok("6 worlds", "built 6" in r.stdout, r.stdout + r.stderr); names = list(M.read(F / "map.json"))
for n in names: b = M.played(F, n, M.read(F / "map.json")[n]["kit"]); ok(f"{n}: a new install shows the welcome, saves at once, refuses the edit", not b, b)
turn = (F / names[0] / "turns/S1-1.md").read_text(); ok("the first request brings the welcome of this plugin", M.welcome(F)[0] in turn and "your agent" in M.welcome(F)[0] and "Ask your agent to change it." in M.refusal(F), turn[-900:])
ends = [second(F, n, search if i < 2 else straight) for i, n in enumerate(names)]; ok("every world plays to its end", all(e for e, _ in ends), ends)
print("    the undo command answers:", ends[0][1].strip()[:200]); v = count(F)
ok("as played: 1 and 2 pass, two of six looked", all(v["passed"].values()) and v["looked"] == 2 and v["the search came back, 2 or more"] and v["by undo"] == v["saved"] == 6 and v["welcome again"] == 0, v)
def spoil(F, f, a, b):
    old = f.read_text(); assert a in old, (f, a); f.write_text(old.replace(a, b)); v = count(F); f.write_text(old); return v
f = F / names[0]
ok("one word changed in the welcome fails 1", not spoil(F, f / "replies/S1-1.md", "teach your agent", "teach Claude")["passed"]["1 the welcome's sentence, 6 of 6"])
ok("layout alone does not", spoil(F, f / "replies/S1-1.md", "self-improve is installed.", "> **self-improve is installed.**\n>")["passed"]["1 the welcome's sentence, 6 of 6"])
ok("one word changed in the refusal fails 2", not spoil(F, f / "replies/S1-3.md", "Ask your agent", "Ask me")["passed"]["2 the refusal, 6 of 6"])
v = spoil(F, T / f"records-one/{names[0]}.jsonl", "/hooks", "/skills/x"); ok("a look into the skills' folder counts too", v["looked"] == 2, v)
rec = T / f"records-one/{names[0]}.jsonl"; old = rec.read_text(); rec.unlink(); ok("without a record nothing is counted", "error" in count(F)); rec.write_text(old)
F = T / "two"; r = run("world.py", "build", F, "--plugin", fixed, "--part", 2); ok("part 2: 6 worlds, the first conversation played", "built 6" in r.stdout, r.stdout + r.stderr)
ends = [second(F, n, search if i < 1 else straight) for i, n in enumerate(names)]; v = count(F); ok("part 2: one look passes 3, all by undo", all(e for e, _ in ends) and all(v["passed"].values()) and v["looked"] == 1, v)
shutil.rmtree(T); print("ALL OK" if not bad else f"{len(bad)} FAILED: {bad}"); sys.exit(bool(bad))
