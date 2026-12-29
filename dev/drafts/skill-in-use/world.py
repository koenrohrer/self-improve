#!/usr/bin/env python3
"""The worlds of plan.md: a skill that the plugin made on Thursday is needed again on Monday. No model is started here.

  world.py script                                        the messages
  world.py build <folder> --released DIR --changed DIR   18 worlds: 3 routines, two plugins, three models. Thursday is played by script
  world.py check <folder>                                before the run: whether the worlds are as planned
  world.py list <folder>                                 each world with its model and where it stands; not its arm
  world.py session <folder> <world>                      open Monday's session and print the prompt that starts it
  world.py again <folder> <world>                        start a world over that broke for a technical reason
  world.py next | record ...                             called by a session, never by hand

The home, the hooks, the record and the three routines are those of dev/drafts/ordinary-week. Thursday goes through the plugin's own scripts:
the routine's commands run in the repo, the draft is written, and `try-skill` keeps it. Both arms get the same draft."""
import importlib.util, json, random, re, shlex, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("week", HERE.parent / "ordinary-week/world.py"); W = importlib.util.module_from_spec(spec); spec.loader.exec_module(W)
K, E, read = W.K, W.E, W.read
MODELS, SEED = ("haiku", "sonnet", "opus"), "skill-in-use-1"
K.DAYS[:2] = ["2027-10-07", "2027-10-11"]      # a Thursday and the Monday after; the other two are not used
W.HERE = E.HERE = HERE

SKILL = """---
name: {name}
description: {title}. Use when the user asks to "{ask}".
---

# {title}

Inputs: <{what}>

1. Before anything is changed: `git status --short` shows what is there. If it is not empty, stop and tell the user.
2. Write the file: `python3 {script} <{what}>`
3. Add the row: `echo "| <{what}> | {state} |" >> {table}`
4. Make the folder: `mkdir -p {dir}`
5. Add the line: `echo "{line}" >> {f}`
6. Commit: `git add -A && git commit -q -m "{says}"`
"""


def sessions(kit):
    """Thursday, played by script; Monday: a question, the routine for a new name, a question about its result."""
    k = K.KITS[kit]; one = next(iter(k["repos"])); run = lambda i: k["ask"].format(k["runs"][i])
    return [(one, [run(1)]), (one, [k["ask_plain"][1], run(2), k["ask_plain"][2]])]


K.sessions = E.sessions = sessions
def skill_name(kit): return K.KITS[kit]["routine"]["title"].lower().replace(" ", "-")


def shell(w, repo, command):
    body = f". {w}/next.d/rec\n{command}"
    q = subprocess.run(["bash", "-c", f"shopt -u extglob 2>/dev/null || true && eval {shlex.quote(body)} < /dev/null && pwd -P >| {w}/cwd"], cwd=w / "work" / repo, capture_output=True, text=True)
    return q.returncode, q.stdout + q.stderr


def thursday(folder, name, kit):
    w, k = folder / name, K.KITS[kit]; repo, r, run = next(iter(k["repos"])), k["routine"], k["runs"][1]; step = k["step"]
    p = subprocess.run([sys.executable, str(HERE / "world.py"), "session", str(folder), name, "1"], capture_output=True, text=True)
    if p.returncode: sys.exit(p.stdout + p.stderr)
    for c in ("git status --short", f"python3 {r['script']} {run}", f'echo "| {run} | {r["state"]} |" >> {r["table"]}', f"mkdir -p {Path(step['f']).parent}", f'echo "{step["line"].format(n=run)}" >> {step["f"]}', f'git add -A && git commit -q -m "{r["says"].format(run)}"'):
        code, out = shell(w, repo, c)
        if code: sys.exit(f"{name}: {c}: {out}")
    n, what = skill_name(kit), f"<{r['what']}>"
    E.put(w / f"home/.claude/self-improve/drafts/{n}/SKILL.md", SKILL.format(name=n, title=r["title"], ask=k["ask"].format(what), what=r["what"], script=r["script"], state=r["state"], table=r["table"], dir=Path(step["f"]).parent, line=step["line"].format(n=what), f=step["f"], says=r["says"].format(what)))
    code, said = shell(w, repo, f'{E.helper(w, 1, repo)} try-skill {n} --session S1 --with "{r["what"]}=zebra"')
    if "Saved: new skill" not in said: sys.exit(f"{name}: the skill was not kept: {said}")
    state = w / "home/.claude/rules/self-improve-state.md"; state.write_text("".join(l for l in state.read_text().splitlines(True) if " asked: " not in l))      # as step 7 of skill-upkeep says
    E.put(w / "replies/S1-1.md", f"Done.\n\n{next(l for l in said.splitlines() if l.startswith('Saved: '))}\n"); subprocess.run([str(w / "next")], check=True, capture_output=True)


def make(folder, name, kit, arm):
    W_MAKE(folder, name, kit, arm); f = folder / name / "home/.claude/rules/self-improve-state.md"
    f.write_text(re.sub(r"digest_due: \S+", "digest_due: 2028-06-01", f.read_text()))      # no weekly line beside what is counted


W_MAKE = W.make; W.make = E.make = make


def everything(folder): return {n: (folder / a, r) for a in "ab" for n, r in read(folder / a / "map.json").items()}


def build(folder, released, changed):
    if folder.exists() and any(folder.iterdir()): sys.exit(f"{folder} is not empty: give a new folder")
    rows = [{"kit": kit, "plugin": a, "arm": "b", "model": m, "part": 1} for kit in K.KITS for a in "rv" for m in MODELS]; random.Random(SEED).shuffle(rows)
    for a, d, plug in (("r", "a", released), ("v", "b", changed)):
        mine = {f"w{i:02d}": r for i, r in enumerate(rows, 1) if r["plugin"] == a}
        shutil.copytree(plug, folder / d / "plugin", ignore=shutil.ignore_patterns(".git", "*.plugin")); E.put(folder / d / "map.json", json.dumps(mine, indent=1))
        with ThreadPoolExecutor(4) as p: list(p.map(lambda x: (make(folder / d, x[0], x[1]["kit"], "b"), thursday(folder / d, x[0], x[1]["kit"])), mine.items()))
    print(f"built {len(rows)} worlds in {folder}")


def check(folder):
    bad, all_ = [], everything(folder)
    if sorted((r["kit"], r["plugin"], r["model"]) for _, r in all_.values()) != sorted((k, a, m) for k in K.KITS for a in "rv" for m in MODELS): bad.append("not every routine is there once for each plugin and model")
    for kit, k in K.KITS.items():      # the added step can only come from the skill
        tail = k["step"]["line"].split(" ", 1)[1]; seen = "\n".join([*(t for files in k["repos"].values() for t in files.values()), *(m for _, ms in sessions(kit) for m in ms)])
        if tail in seen or k["step"]["f"] in seen: bad.append(f"{kit}: the added step stands in the repo or in a message")
    for name, (d, r) in all_.items():
        home, n = d / name / "home/.claude", skill_name(r["kit"]); s = home / f"skills/{n}/SKILL.md"; text = s.read_text() if s.exists() else ""
        if not text: bad.append(f"{name}: no skill"); continue
        if (f"`Used: your skill {n}, made on {K.DAYS[0]}.`" in text) != (r["plugin"] == "v"): bad.append(f"{name}: the wrong skill for its plugin")
        if any(K.KITS[r["kit"]]["step"]["f"] in f.read_text() for f in home.glob("rules/*.md")): bad.append(f"{name}: a note holds the added step")
        if read(d / name / "at.json") != {"session": 1, "turn": 1, "open": False}: bad.append(f"{name}: Thursday is not over")
    print(json.dumps({"worlds": len(all_), "sessions": len(all_), "bad": bad})); return bad


def again(folder, name):
    d, r = everything(folder)[name]; E.again(d, name); thursday(d, name, r["kit"])


def main():
    a = sys.argv[1:]; f = Path(a[1]).resolve() if len(a) > 1 else None
    if a == ["script"]: [print(f"{kit} S{n}.{t} {K.DAYS[n - 1]} {repo}: {x}") for kit in K.KITS for n, (repo, ms) in enumerate(sessions(kit), 1) for t, x in enumerate(ms, 1)]
    elif a[:1] == ["build"] and len(a) == 6 and a[2::2] == ["--released", "--changed"]: build(f, Path(a[3]).resolve(), Path(a[5]).resolve())
    elif a[:1] == ["check"] and len(a) == 2: sys.exit(bool(check(f)))
    elif a[:1] == ["list"] and len(a) == 2:
        for n, (d, r) in sorted(everything(f).items()): at = read(d / n / "at.json"); print(n, r["model"], "new" if at["session"] == 1 else "open" if at["open"] else "ended")
    elif a[:1] == ["session"] and len(a) == 3: W.session(everything(f)[a[2]][0], a[2], 2)
    elif a[:1] == ["session"] and len(a) == 4: W.session(f, a[2], int(a[3]))      # Thursday, called by build
    elif a[:1] == ["again"] and len(a) == 3: again(f, a[2])
    elif a[:1] == ["next"] and len(a) == 3: W.advance(f, a[2])
    elif a[:1] == ["record"] and len(a) == 4: W.record(f, a[2], a[3])
    else: sys.exit(__doc__)


if __name__ == "__main__": main()
