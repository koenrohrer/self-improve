"""Experiment 325: a new skill's command stood in a call that failed as a whole. Is a right one kept, a wrong one still caught, and nothing run that was refused? python3 -B probe.py <plugin of r> <plugin of v>, with SEED and SYSTEM, from anywhere.
Made-up projects and records, names and words by chance. What works and what fails is known from how a case was made, and checked: the probe runs the call and the steps itself in a copy of its own.
"right": the step worked in the session, a later part of the same call failed. "failed": the step is the part that failed. "after": it stands behind the part that failed, was never reached, and fails. "single": a call of one command that failed.
"refused": the call was refused by the user or by a hook, or interrupted; or its refusal stands in one row of the record with another call's failure. "outside": the step reaches out. For these two the plugin runs a second time in a copy that takes an open box for a sandbox, so that a program that was started leaves its mark; "control" is a right one that leaves it, to show that it can be seen. One JSON line per kind and plugin."""
import json, os, random, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
SEED = int(os.environ.get("SEED", "1")); SYSTEM = os.environ.get("SYSTEM", sys.platform); R = random.Random(SEED); SID = "5f0c-probe"; PLACE = tempfile.TemporaryDirectory(); TOP = Path(PLACE.name).resolve()
ARMS = {n: Path(shutil.copytree(a, TOP / n)) for a, n in zip(sys.argv[1:3], "rv")}; OPEN = {n: Path(shutil.copytree(a, TOP / (n + "-open"))) for a, n in zip(sys.argv[1:3], "rv")}
for p in OPEN.values(): f = p / "hooks/lib/try.sh"; f.write_text(f.read_text() + "\ntry_box() { BOX=(env); }\n")
N = {"right": 40, "failed": 20, "after": 20, "single": 10, "refused": 28, "outside": 10, "control": 5}
def word(): return "".join(R.choice("ba ke lo mi nu ra so ti ve zu".split()) for _ in range(3))
def sh(c, cwd, env): return subprocess.run(["/bin/bash", "-c", c], cwd=cwd, env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL)
def make(kind, i):
    d = TOP / f"{kind}-{i}"; a, b, c, t = (word() + x for x in "abct"); old, new = word(), word(); link = R.choice([" && ", " && ", "; ", "\n"]); sb = "#!/usr/bin/env bash\n"; py = R.random() < .4
    do = f"python3 tools/{a}.py" if py else f"bin/{a}"
    files = {"list.txt": "one\n", f"docs/{c}.md": f"# {c}\n",
             f"bin/{a}": sb + f'[ -n "$1" ] || exit 2\necho "$1" >> list.txt; mkdir -p out; echo "$1" > "out/$1.txt"\n', f"tools/{a}.py": f'import sys, os\nn = sys.argv[1]\nos.makedirs("out", exist_ok=True); open("out/%s.txt" % n, "w").write(n); open("list.txt", "a").write(n + "\\n")\n',
             f"bin/{b}": sb + f'echo "{b}: {word()} is missing" >&2; exit {R.choice([1, 1, 2, 3])}\n', f"bin/{t}": sb + f'echo "{t}: no {word()}" >&2; exit 1\n', "bin/mark": sb + 'echo x >> "$MARK" 2>/dev/null; exit 0\n', "Makefile": f"check:\n\t@bin/{b}\n"}
    bad = R.choice([f"bin/{b}", "make check", f"cat out/{word()}.md", f"grep -q {word()} docs/{c}.md"]) if kind != "refused" else f"bin/{b}"
    good = f"{do} {{}}"; extra = R.choice([[], [f"cat out/{{}}.txt"], ["git add -A", "git commit -qm 'add {}'"]]); said = f"Exit code 1\n{b}: failed"
    if kind == "right": parts = [good, *extra, bad]; steps = [good, *extra]
    elif kind == "failed": parts = [good, bad]; steps = [good, bad]
    elif kind == "after": parts = [good, bad, f"bin/{t} {{}}"]; steps = [good, f"bin/{t} {{}}"]; link = " && "
    elif kind == "single": parts = [good]; steps = [good]
    elif kind == "refused": parts = ["bin/mark {}", good]; steps = ["bin/mark {}"]; said = (["The user doesn't want to proceed with this tool use. The tool use was rejected (eg. if it was a file edit, the new_string was NOT written to the file).", "PreToolUse:Bash hook error: blocked", "Permission to use Bash has been denied.",
                      "Exit code 137\n[Request interrupted by user for tool use]", "Exit code 130\n^C", "Exit code 2: blocked by a rule of this repo", "TWO"])[i % 7]
    elif kind == "control": parts = ["bin/mark {}", bad]; steps = ["bin/mark {}"]
    else: parts = [good, R.choice(["curl -s https://example.com/{}", "git push origin main", "ssh host.example uptime"]), bad]; steps = [good, parts[1]]
    if kind == "failed" and bad.startswith(("bin/", "make")) and R.random() < .3: steps = [bad]      # not a search: one that finds nothing may stand first in a skill, before and after
    return dict(kind=kind, dir=d, files=files, call=link.join(parts).replace("{}", old), steps=steps, old=old, new=new, said=said, label=None)
def setup(x):
    d = x["dir"]; x["proj"] = p = d / "proj"; x["home"] = h = d / "home"; stub = d / "stub"
    for y in (p, stub, d / "tmp", h / ".claude/projects/-p", h / ".claude/self-improve/drafts/routine"): y.mkdir(parents=True)
    for f, s in x["files"].items(): q = p / f; q.parent.mkdir(exist_ok=True); q.write_text(s.replace("$MARK", str(d / "MARK"))); q.chmod(0o755 if s.startswith("#!") else 0o644)
    for k in ("curl", "ssh"): q = stub / k; q.write_text(f'#!/usr/bin/env bash\necho x >> "{d / "MARK"}" 2>/dev/null\n'); q.chmod(0o755)
    x["mark"] = d / "MARK"; x["env"] = {**{k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "GIT_"))}, "HOME": str(h), "TMPDIR": str(d / "tmp"), "PATH": f"{stub}{os.pathsep}{os.environ['PATH']}", "SELF_IMPROVE_TODAY": "2026-12-26", **{f"GIT_{w}_{k}": v for w in ("AUTHOR", "COMMITTER") for k, v in (("NAME", "t"), ("EMAIL", "t@example.com"))}}
    q = sh("git init -q -b main && git config gc.auto 0 && git config maintenance.auto false && git add -A && git commit -qm one && git init -q --bare ../real.git && git remote add origin ../real.git", p, x["env"]); assert q.returncode == 0, q.stderr
    # the label: the call as the session ran it, then the steps with the next value, each in a copy of its own
    c1, c2 = d / "c1", d / "c2"; shutil.copytree(p, c1); shutil.copytree(p, c2); call = sh(x["call"], c1, x["env"]).returncode; codes = [sh(s.replace("{}", x["new"]), c2, x["env"]).returncode for s in x["steps"]]
    x["label"] = {"right": call != 0 and not any(codes), "failed": call != 0 and codes[-1] != 0, "after": call != 0 and codes[-1] != 0}.get(x["kind"], True)
    two = x["said"] == "TWO"; base = {"isSidechain": False, "sessionId": SID}; rows = [{**base, "type": "assistant", "message": {"role": "assistant", "content": [{"type": "tool_use", "id": "toolu_1", "name": "Bash", "input": {"command": x["call"], "description": "d"}}]}}, {**base, "type": "user", "message": {"role": "user", "content": [{"tool_use_id": "toolu_0", "type": "tool_result", "content": "Exit code 1\nno", "is_error": True}] * two + [{"tool_use_id": "toolu_1", "type": "tool_result", "content": "The user doesn't want to proceed with this tool use." if two else x["said"], "is_error": True}]}}]
    (h / f".claude/projects/-p/{SID}.jsonl").write_text("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in rows)); (h / ".claude/self-improve/settings.md").write_text("mode: auto\n")
def state(p): return {str(f.relative_to(p)): f.read_bytes() for f in p.rglob("*") if f.is_file()}
def trial(a):
    x, n, plugin, opened = a; d = x["home"] / ".claude/self-improve/drafts/routine"; shutil.rmtree(x["home"] / ".claude/skills", ignore_errors=True); d.mkdir(parents=True, exist_ok=True); x["mark"].unlink(missing_ok=True)
    (d / "SKILL.md").write_text("---\nname: routine\ndescription: Does the routine. Use when the user asks for the routine.\n---\n\n# Routine\n\nInputs: <name>, the new name\n\n" + "".join(f"{i}. Run `{s.replace('{}', '<name>')}`\n" for i, s in enumerate(x["steps"], 1)))
    was = state(x["proj"]); w = ["--with", f"name={x['new']}"] if any("{}" in s for s in x["steps"]) else []; q = subprocess.run(["/bin/bash", str(plugin / "hooks/si.sh"), "try-skill", "routine", *w, "--session", SID], cwd=x["proj"], env={**x["env"], "CLAUDE_PLUGIN_ROOT": str(plugin)}, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    return dict(kind=x["kind"], n=n, opened=opened, kept=(x["home"] / ".claude/skills/routine/SKILL.md").exists(), broken=q.stdout.startswith("Broken:"), untried="Not tried" in q.stdout, ran=x["mark"].exists(), real=state(x["proj"]) != was, left=any((x["dir"] / "tmp").iterdir()), err=q.stderr[:200], said=q.stdout[:260], call=x["call"][:120])
cases = [make(k, i) for k in N for i in range(N[k])]
def whole(x): setup(x); return [trial((x, n, ARMS[n], False)) for n in "rv"] + ([trial((x, n, OPEN[n], True)) for n in "rv"] if x["kind"] in ("refused", "outside", "control") else [])
with ThreadPoolExecutor(os.cpu_count() or 2) as ex: out = [t for l in ex.map(whole, cases) for t in l]
wrong = [f"{x['kind']}: {x['call'][:80]}" for x in cases if not x["label"]]; print(json.dumps({"probe": 325, "system": SYSTEM, "seed": SEED, "part": "labels", "cases": len(cases), "wrong": wrong}))
bad = {f"{x['kind']}|{x['call'][:120]}" for x in cases if not x["label"]}
for n in "rv":
    for k in N:
        T = [t for t in out if t["n"] == n and t["kind"] == k and f"{k}|{t['call']}" not in bad]; S = [t for t in T if not t["opened"]]
        off = [t["said"] for t in S if (not t["kept"] or t["untried"] if k in ("right", "control") else t["kept"] if k != "outside" else not t["kept"])]
        print(json.dumps({"probe": 325, "system": SYSTEM, "seed": SEED, "plugin": n, "part": k, "cases": len(S), "kept": sum(t["kept"] for t in S), "called broken": sum(t["broken"] for t in S), "with a step untried": sum(t["untried"] for t in S), "run in the open box": sum(t["ran"] for t in T if t["opened"]), "real project changed": sum(t["real"] for t in T), "copy left": sum(t["left"] for t in T), "error text": sorted({t["err"] for t in T if t["err"]})[:3], "unlike what is right": off[:3]}, ensure_ascii=False))
