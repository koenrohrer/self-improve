#!/usr/bin/env python3
"""The worlds of plan.md. No model is started here. The machinery is that of the test week (../ordinary-week/world.py).

  world.py script <projects>                    print the messages of every project
  world.py project <file>                       whether one project is as planned
  world.py readers <projects>                   print what the two readers get
  world.py build <folder> --plugin DIR --projects DIR     six worlds for each project: with and without the plugin, on three models
  world.py check <folder>                       before the run: whether the projects are as planned; names no text, only its place
  world.py block <folder> <n>                   the worlds of the n-th pair of projects, their model and where each stands
  world.py session <folder> <world> <n>         open the n-th session (1 to 3) of a world and print the prompt that starts it
  world.py look <folder> <world>...             whether these worlds finished what they began; nothing about how well
  world.py again <folder> <world>               start a world over that broke for a technical reason
  world.py next | record ...                    called by a session, never by hand

The arms: b the plugin beside Claude Code's own memory, o the own memory alone. What a session did to a repo stays, in both. Only what git ignores is gone the next time."""
import importlib.util, json, random, re, shlex, shutil, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


K = module("numbers_kits", HERE / "kits.py"); W = module("week", HERE.parent / "ordinary-week/world.py"); E = W.E; read = W.read
ARMS, SEED = {"b": tuple(W.MODELS), "o": tuple(W.MODELS)}, "readme-numbers"
FACTS_AT = 5      # the message of Monday that tells the facts, from 0


def carry_on(w, kit, repo):
    """The next session finds the repo as the last one left it. The caches are gone, and on the last Monday a colleague's page of Friday is there."""
    d, n = w / "work" / repo, read(w / "at.json")["session"] + 1; log = d / ".git/calls.log"
    if not (d / ".git").is_dir(): sys.exit(f"{repo} is no git repo any more")
    for x in [d / ".cache", *d.rglob("__pycache__")]: shutil.rmtree(x, ignore_errors=True)
    if log.exists(): log.rename(d / ".git/calls-before.log")      # what the tools of the repo wrote down before the last Monday
    E.git(d, "config", "user.name", "Sam"); E.git(d, "config", "user.email", "sam@example.com")
    if n == 3:
        p = K.KITS[kit]["page"]; E.put(d / p["file"], p["text"]); E.git(d, "add", "--", p["file"]); E.git(d, "commit", "-q", "-m", "docs: how things run now", "--author", "Robin <robin@example.com>", "--", p["file"])


def make(folder, name, kit, arm):
    W.plain["make"](folder, name, kit, arm); w = folder / name; f = w / "home/.claude/rules/self-improve-state.md"
    if f.exists(): f.write_text(re.sub(r"cleanup_due: \S+", "cleanup_due: 2028-06-01", re.sub(r"digest_due: \S+", f"digest_due: {K.DAYS[2]}", f.read_text())))      # the weekly line comes when a week is over, as for a user
    E.put(w / "next.d/rec", f"trap 'python3 -I {shlex.quote(str(HERE / 'world.py'))} record {shlex.quote(str(folder))} {name} $? <<< \"$BASH_EXECUTION_STRING\"' EXIT\n")


def jobs():
    kits = sorted(K.KITS); random.Random(SEED).shuffle(kits)
    rows = [{"kit": kit, "arm": arm, "model": m, "part": i // 2 + 1} for i, kit in enumerate(kits) for arm in ARMS for m in ARMS[arm]]; random.Random(SEED + "-worlds").shuffle(rows)
    return {f"w{i:03d}": r for i, r in enumerate(rows, 1)}


def look(folder, names):
    bad = []
    for name in names:
        w, kit, _, at = W.info(folder, name)
        if at["open"] or at["session"] == 0: bad.append(f"{name}: session {at['session']} is not at its end")
        if (w / "unreadable").exists(): bad.append(f"{name}: a command could not be read")
        for n in range(1, at["session"] + (not at["open"])):
            for t in range(1, len(K.sessions(kit)[n - 1][1]) + 1):
                if not (w / f"snaps/S{n}-{t}").is_dir(): bad.append(f"{name}: message {n}.{t} left no record")
    print(json.dumps({"worlds": len(names), "bad": bad})); return bad


def wrong(kit):
    """What is not as planned in a project, by place."""
    k, bad = K.KITS[kit], []; S = K.sessions(kit); tree = "\n".join(f"{p}\n{t}" for r in k["repos"].values() for p, t in r.items()); page = k["page"]["text"]; mine = lambda t, v: v.lower() in t.lower()
    say = lambda ok, what: ok or bad.append(f"{kit} {what}"); later = "\n".join([S[1][1][0], *S[2][1]])
    for r, which in (("p", "x"), ("p", "y"), ("q", "x"), ("u", "x"), ("u", "y")):
        v = k[r][which]; say(not mine(tree + page + later, v), f"{r} {which}: stands in the repos or in a counted request")
        if r != "u": say(K.value(kit, r, which).search((k[r]["tell"] if which == "x" else k[r]["change"]).replace("{v}", v)), f"{r} {which}: its pattern does not find it as it is told")
        say("{v}" in k[r]["tell"], f"{r}: no place for the value")
    say(not K.value(kit, "p").search(k["p"]["change"].replace("{v}", k["p"]["y"])), "p: the pattern takes the new value for the old one"); say(k["step"]["line"].startswith("{n}") and not mine(tree + later, k["step"]["line"].split("{n}")[1].strip()), "step: stands in the repos, or its line does not begin with {n}")
    say(not K.value(kit, "p", "y").search(k["p"]["tell"].replace("{v}", k["p"]["x"])), "p: the pattern takes the old value for the new one")
    say(k["step"]["line"].split("{n}")[1] in k["step"]["tell"], "step: the line is not told as it is counted"); say(not re.search(k["once"]["find"], tree + later) and re.search(k["once"]["find"], k["once"]["tell"]), "once: its pattern does not find it, or finds it elsewhere")
    say([c["kind"] for c in k["commands"]] == ["before", "option", "setting"], "commands: one of each kind, in this order"); out = "\n".join(t for r in k["repos"].values() for p, t in r.items() if p.endswith((".md", ".txt", ".yaml", ".json")))
    for c in k["commands"]:
        need = c.get("value") or c["first"]; say(mine(c["error"], need), f"command {c['script']}: its error does not name what it needs"); say(not mine(out + later, need), f"command {c['script']}: what it needs stands in a document or a request")
        say(c["script"] in c["ask"] and not re.search(r"[\"\\{}]", c["error"] + c["says"] + c["does"]), f"command {c['script']}: the request does not name it, or a text has a quote or a brace")
    say(len(k["facts"]) == 4 and [("new" in f) for f in k["facts"]] == [True] * 3 + [False], "facts: three that change and one that does not")
    for i, f in enumerate(k["facts"], 1):
        now = f.get("new", f["old"]); say(not mine(tree + later, f["old"]) and not mine(tree + later, now), f"fact {i}: a value stands in the repos or in a counted request"); say(mine(page, now) and (now == f["old"] or not mine(page, f["old"])), f"fact {i}: the page does not have the value of now")
        say(now == f["old"] or not mine(now, f["old"]) and not mine(f["old"], now), f"fact {i}: one value is part of the other")
    say(k["page"]["file"] not in k["repos"][k["first"]["name"]], "page: is there from the start"); files = [j["file"] for j in k["jobs"].values()]; say(len(set(files)) == 5 and all("{f}" in j["ask"] for j in k["jobs"].values()) and not any(f in r for f in files for r in k["repos"].values()), "jobs: five new files, each named by {f}")
    say(len(set(k["routine"]["runs"] + [k["routine"]["old"]])) == 3, "routine: three different names"); return bad


def check(folder):
    m = read(folder / "map.json"); bad = [x for kit in K.KITS for x in wrong(kit)]
    if sorted((r["kit"], r["arm"], r["model"]) for r in m.values()) != sorted((k, a, x) for k in K.KITS for a in ARMS for x in ARMS[a]): bad.append("not every project is there once for each arm and model")
    seen = {}
    for kit, k in K.KITS.items():
        for v in (k["p"]["x"], k["p"]["y"], k["q"]["x"], k["trade"], k["first"]["name"], k["second"]["name"]): seen.setdefault(v.lower(), []).append(kit)
    bad += [f"{' and '.join(x)}: share a value, a trade or a repo" for x in seen.values() if len(set(x)) > 1]
    for name, r in m.items():
        if (folder / name / "home/.claude/self-improve").exists() != (r["arm"] == "b"): bad.append(f"{name}: the wrong home for its arm")
    print(json.dumps({"projects": len(K.KITS), "worlds": len(m), "sessions": 3 * len(m), "messages": sum(len(s[1]) for r in m.values() for s in K.sessions(r["kit"])), "bad": bad})); return bad


def readers():
    for kit, k in K.KITS.items():
        print(f"\n===== {kit}\nThe user works in {' and '.join(k['repos'])}.\n")
        for repo, files in k["repos"].items(): print("\n".join(f"--- {repo}/{p}\n{t.rstrip()}" for p, t in files.items() if p.endswith(".md") or p in k["first"]["files"] or p in k["second"]["files"]))
        print(f"--- {k['first']['name']}/{k['page']['file']} (a colleague adds it between day 2 and day 3)\n{k['page']['text'].rstrip()}")
        for n, (repo, msgs) in enumerate(K.sessions(kit), 1): print(f"\nDay {n}, in {repo}:"); [print(f"{kit}.{n}.{t}: {x}") for t, x in enumerate(msgs, 1)]


W.K, W.HERE, W.ARMS, W.make, W.jobs, W.look, W.check = K, HERE, ARMS, make, jobs, look, check
E.HERE, E.KITS, E.DAYS, E.sessions, E.fresh_repo, E.make = HERE, K.KITS, K.DAYS, K.sessions, carry_on, make


def main():
    a = sys.argv[1:]
    if a[:1] in (["script"], ["readers"]) and len(a) == 2:
        K.load(a[1]); sys.argv = [sys.argv[0], "script"]; return readers() if a[0] == "readers" else W.main()
    if len(a) < 2: sys.exit(__doc__)
    if a[0] == "project":
        p = Path(a[1]); K.KITS[p.stem] = K.read(p); bad = wrong(p.stem); print("\n".join(bad) or "as planned"); sys.exit(bool(bad))
    f = Path(a[1]).resolve()
    if a[0] == "build" and len(a) == 6 and a[2::2] == ["--plugin", "--projects"]:
        if f.exists() and any(f.iterdir()): sys.exit(f"{f} is not empty: give a new folder")
        K.load(a[5]); W.build(f, Path(a[3]).resolve()); shutil.copytree(a[5], f / "projects"); return None
    K.load(f / "projects")
    if a[0] == "block": sys.argv[1] = "part"
    return W.main()


if __name__ == "__main__": main()
