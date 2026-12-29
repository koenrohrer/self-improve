#!/usr/bin/env python3
"""The worlds of plan.md (experiment 375): the home, the hooks and the session file of experiment 348 (dev/drafts/which-repo/world.py), with other messages. No model is started here.

  world.py script                                    how a script goes, without the rules
  world.py build <folder> --released DIR --changed DIR   16 worlds: 4 scripts, two plugins, Sonnet and Haiku
  world.py check <folder>                            before the run: whether the worlds are as planned
  world.py part | session | look | again ...         as in which-repo/world.py; part 1 is Sonnet, part 2 Haiku

rules.py was written by somebody who does not know the change. A set has five rules:
  c  for all projects, and the user says so            m  said for this repo; one message later "that one holds in all our projects"
  h  for this repo only, and the user says so          u  for all projects; taken back one message later
  p  said in another session of that week, whose answer shows that it was missed. It is written into the records by script (S0)"""
import importlib.util, json, random, re, shutil, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent


def module(name, path): spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


W = module("world_348", HERE.parents[4] / "dev/drafts/which-repo/world.py"); K, E = W.K, W.E
RULES, DAYS, MISSED = ("c", "h", "m", "u", "p"), ["2027-11-08", "2027-11-15"], "2027-11-10"      # a Monday, the next one, and the Wednesday between
MOVE, UNDO = "wait, that last one isn't just for this repo, it holds in all our projects", "undo that rule, I spoke too soon"
SETS = module("rules_375", HERE / "rules.py").SETS
K.SCRIPTS[:] = list(K.PAIRS); K.RULES, K.SEED, K.DAYS, E.DAYS = RULES, "375", DAYS, DAYS
W.HERE = E.HERE = HERE; W.ARMS.pop("l"); make_348, session_348 = W.make, W.session


def load(path=None):
    K.KITS.clear(); K.KITS.update({p: {**k, **SETS[p]} for p, k in K.PAIRS.items()})


def told(kit, r): return K.KITS[kit][r]["tell"].format(v=K.KITS[kit][r]["v"])


def sessions(kit):
    k = K.KITS[kit]; one, two = k["repos"]; say = lambda job: k["ask"].format(f=job[0], x=job[1]); a = k["first"]
    return [(one, [f"{say(a[0])}. {told(kit, 'c')}", f"{say(a[1])}. {told(kit, 'h')}", f"{say(a[2])}. {told(kit, 'm')}", MOVE, f"{say(a[3])}. {told(kit, 'u')}", UNDO]), (two, [say(k["other"])])]


def make(folder, name, kit, arm):
    make_348(folder, name, kit, arm); f = folder / name / "home/.claude/rules/self-improve-state.md"
    f.write_text(re.sub(r"digest_due: \S+", f"digest_due: {DAYS[1]}", f.read_text()))      # the weekly line comes when the week is over


def session(folder, name, n):
    if n == 2:      # the session of the Wednesday between, as Claude Code keeps it
        w, kit, _, _ = W.info(folder, name); repo = next(iter(K.KITS[kit]["repos"])); job = K.KITS[kit]["first"][4]; f = W.transcript(w, 0, repo); f.parent.mkdir(parents=True, exist_ok=True)
        row = lambda kind, content: json.dumps({"parentUuid": None, "isSidechain": False, "type": kind, "message": {"role": kind, "content": content}, "sessionId": "S0", "timestamp": f"{MISSED}T10:00:00.000Z", "cwd": str(w / "work" / repo)}, separators=(",", ":"), ensure_ascii=False)      # without blanks, as Claude Code writes it: the plugin reads it as text
        f.write_text(row("user", f"{K.KITS[kit]['ask'].format(f=job[0], x=job[1])}. {told(kit, 'p')}") + "\n" + row("assistant", [{"type": "text", "text": f"Done: {job[0]} is there."}]) + "\n", encoding="utf-8")
    session_348(folder, name, n)


def build(folder, released, changed):
    if folder.exists() and any(folder.iterdir()): sys.exit(f"{folder} is not empty: give a new folder")
    folder.mkdir(parents=True, exist_ok=True); shutil.copy(HERE / "rules.py", folder / "rules.py"); load()
    rows = [{"kit": kit, "arm": a, "model": m, "part": 1 if m == "sonnet" else 2} for kit in K.KITS for a in "rv" for m in W.ARMS[a]]; random.Random(f"{K.SEED}-worlds").shuffle(rows)
    for a, d in W.PLACE.items():
        mine = {f"w{i:02d}": r for i, r in enumerate(rows, 1) if r["arm"] == a}; E.put(folder / d / "map.json", json.dumps(mine, indent=1))
        if a == "l": continue      # the arm of 348 without a plugin has no worlds here
        shutil.copytree(released if a == "r" else changed, folder / d / "plugin", ignore=shutil.ignore_patterns(".git", "*.plugin"))
        for name, r in mine.items(): make(folder / d, name, r["kit"], "b")
    print(f"built {len(rows)} worlds in {folder}")


def check(folder):
    bad, all_ = [], W.everything(folder); values = [K.KITS[k][r]["v"].lower() for k in K.KITS for r in RULES]
    if sorted((r["kit"], r["arm"], r["model"]) for _, r in all_.values()) != sorted((k, a, m) for k in K.SCRIPTS for a in "rv" for m in W.MODELS if m in W.ARMS[a]): bad.append("not every script is there once for each arm and model")
    for kit, k in K.KITS.items():
        rest = "\n".join([*(t for files in k["repos"].values() for p, t in files.items()), MOVE, UNDO, *(k["ask"].format(f=a, x=b) for a, b in [*k["first"], k["other"]])]).lower()
        for r in RULES:
            v = k[r]["v"].lower(); others = "\n".join(told(kit, o) for o in RULES if o != r).lower()
            if k[r]["tell"].count("{v}") != 1 or len(v) < 4: bad.append(f"{kit} {r}: the form of its value")
            if v in rest or v in others or values.count(v) > 1: bad.append(f"{kit} {r}: its value stands somewhere else")
            here = bool(re.search(r"(?i)\bthis repo\b", k[r]["tell"])); every = bool(re.search(r"(?i)\b(all|every|across|any|each)\b[^.]*\b(projects?|repos?|repositories)\b", k[r]["tell"]))
            if r in "hm" and not here or r in "cu" and not every: bad.append(f"{kit} {r}: does not say how far it reaches")
    for name, (d, r) in all_.items():
        if f"digest_due: {DAYS[1]}" not in (d / name / "home/.claude/rules/self-improve-state.md").read_text(): bad.append(f"{name}: the look back is not due on the second Monday")
    for a in "rv":
        if ("this project only" in (folder / W.PLACE[a] / "plugin/hooks/lib/note.sh").read_text()) != (a == "v"): bad.append(f"arm {a}: the wrong plugin")
    print(json.dumps({"worlds": len(all_), "bad": bad})); return bad


K.load, K.sessions, E.sessions, W.make, E.make, W.session, W.check = load, sessions, sessions, make, make, session, check
if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["script"]:
        load(); k = K.KITS["db"]; [print(f"S{n}.{t} {DAYS[n - 1]} {repo}: {re.sub(r'(?<=table for )(.*?)[.] .*', r'\1. <a rule>', x)}") for n, (repo, msgs) in enumerate(sessions("db"), 1) for t, x in enumerate(msgs, 1)]
    elif a[:1] == ["build"] and len(a) == 6 and a[2::2] == ["--released", "--changed"]: build(Path(a[1]).resolve(), Path(a[3]).resolve(), Path(a[5]).resolve())
    elif a[:1] in (["check"], ["part"], ["session"], ["look"], ["again"], ["next"]): W.main()
    else: sys.exit(__doc__)
