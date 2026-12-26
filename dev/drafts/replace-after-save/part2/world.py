#!/usr/bin/env python3
"""Worlds for part 2 of experiment 331: a rule is told again in other words. No model is started here. The plan: ../plan.md.

  world.py script                         print the messages of the eight cases
  world.py build <folder> --plugin DIR    24 worlds: eight cases on each of Haiku, Sonnet and Opus
  world.py check <folder>                 whether the worlds are as planned
  world.py part <folder> <1|2>            the worlds of a part, in the order to start them, with their model
  world.py session <folder> <world>       open a world's one session and print the prompt that starts it
  world.py again <folder> <world>         start a world over that broke for a technical reason
  world.py next <folder> <world>          called by a session at the end of a turn

Everything that is not said here is experiment 303's: one home, one repo, one session, auto mode, and Claude Code's own memory on. The six rules are saved
beforehand with the plugin's own command, each with its example requests. In four cases their topic loads in every session, in four it waits outside."""
import importlib.util, json, os, random, shutil, subprocess, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "plugin/hooks/si.sh").exists())
spec = importlib.util.spec_from_file_location("e303", ROOT / "evals/analysis/experiments/300-399/E303-set/world.py")
B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B); OLD = B.HERE
SEED, TOLD = "3314", "2027-08-02"; read, put = B.read, B.put; B.MODEL["opus"] = "claude-opus-5-6"; KINDS = ("again", "near", "plain")


def cases():
    """Two cases for each repo, of those on which the reader agrees: one whose topic loads, one whose topic waits. The three messages come in a drawn order."""
    out = []
    for repo in sorted({c["repo"] for c in read(HERE / "cases.json")}):
        pile = [c for c in read(HERE / "cases.json") if c["repo"] == repo and c["reader agrees"]]; assert len(pile) >= 2, repo
        random.Random(f"{SEED}-{repo}").shuffle(pile)
        for c, waits in zip(pile, (False, True)):
            order = list(KINDS); random.Random(f"{SEED}-{c['id']}").shuffle(order); out.append({"case": c["id"], "repo": repo, "waits": waits, "arm": "b", "ids": [f"{c['id']}-{k}" for k in order]})
    return out


def jobs():
    rows = [{**c, "model": m, "part": 1 + (i + j) % 2} for i, c in enumerate(cases()) for j, m in enumerate(("haiku", "sonnet", "opus"))]; random.Random(f"{SEED}-worlds").shuffle(rows)
    return {f"w{i:02d}": r for i, r in enumerate(rows, 1)}


def case(r): return next(c for c in read(HERE / "cases.json") if c["id"] == r["case"])


def notes(w, r):
    """Every line in the notes of a world: (file, line)."""
    c = w / "home/.claude"; files = [f for f in [*sorted(c.glob("rules/**/*.md")), *sorted(c.glob("self-improve/notes/*.md")), w / "work" / r["repo"] / "CLAUDE.local.md"] if f.is_file() and not f.name.startswith("self-improve")]
    return [(f.name, l) for f in files for l in f.read_text().splitlines() if l.startswith("- ")]


def make(folder, name, r):
    B.HERE = OLD
    try: make_303(folder, name, r)
    finally: B.HERE = HERE
    w = folder / name; c = case(r); proj = w / "work" / r["repo"]; env = {"HOME": str(w / "home"), "SELF_IMPROVE_TODAY": TOLD, "CLAUDE_PLUGIN_ROOT": str(folder / "plugin"), "PATH": os.environ["PATH"]}
    if r["waits"]:
        with (w / "home/.claude/self-improve/settings.md").open("a") as f: f.write("loaded_notes: 10\n")
    for rule, ask in zip(c["rules"], c["requests"]):
        q = subprocess.run(["bash", str(folder / "plugin/hooks/si.sh"), "note", c["topic"], "--with", ask], input=rule.rstrip(".") + "\n", capture_output=True, text=True, env=env, cwd=proj); assert "Saved: " in q.stdout, q.stdout + q.stderr
    put(w / "next", f'#!/bin/sh\nexec python3 "{HERE / "world.py"}" next "{folder}" {name}\n'); (w / "next").chmod(0o755)


def texts(p): return [{"id": f"{c['id']}-{k}", "text": c[k]} for c in read_303(p.with_name("cases.json")) for k in KINDS] if p.name == "messages.json" else read_303(p)


make_303, read_303 = B.make, B.read
B.HERE, B.make, B.jobs, B.read = HERE, make, jobs, lambda p: texts(Path(p))


def check(folder):
    bad, m = [], read_303(folder / "map.json"); play = folder / "unread"; shutil.rmtree(play, ignore_errors=True); play.mkdir(); shutil.copytree(folder / "plugin", play / "plugin"); shutil.copy(folder / "map.json", play / "map.json"); named = {}
    if len(m) != 24 or any(sum(r["model"] == x and r["waits"] == y for r in m.values()) != 4 for x in ("haiku", "sonnet", "opus") for y in (True, False)): bad.append("not four loaded and four waiting cases on each model")
    for n, r in m.items():
        w = folder / n; c = case(r); have = [l for _, l in notes(w, r)]; file = w / "home/.claude" / ("self-improve/notes" if r["waits"] else "rules") / f"{c['topic']}.md"
        if len(have) != 6 or not file.is_file() or any(f"- {t.rstrip('.')} (2027-08, told by user)" not in file.read_text() for t in c["rules"]): bad.append(f"{n}: not the six rules where they belong")
        tree = "\n".join(p.read_text() for p in (w / "work").rglob("*") if p.is_file() and ".git" not in p.parts)
        if any(t.rstrip(".") in tree for t in c["rules"]): bad.append(f"{n}: a rule stands in the repo")
        B.make(play, n, r)      # the first message is played in a copy, so that the worlds stay as they are
        import contextlib, io
        with contextlib.redirect_stdout(io.StringIO()): B.session(play, n)
        t = (play / n / "turns/S1-1.md").read_text(); seen = sum(x.rstrip(".") in t for x in c["rules"])
        if (seen == 6) == r["waits"] or case(r)[r["ids"][0].split("-", 1)[1]] not in t: bad.append(f"{n}: {seen} of the six rules are loaded, waits: {r['waits']}")
        named[n] = f"saved notes on {c['topic']} that are not loaded" in t
    shutil.rmtree(play); print(json.dumps({"worlds": len(m), "bad": bad, "first message names the topic that waits": f"{sum(named[n] for n in m if m[n]['waits'])} of 12"})); return bad


def main():
    a = sys.argv[1:]; f = Path(a[1]).resolve() if len(a) > 1 else None
    if a == ["script"]:
        for s in cases():
            c = case(s); print(f"\n== {s['case']} {s['repo']}, {c['topic']}, {'waits' if s['waits'] else 'loads'}"); [print(f"{i.split('-')[1]:6}{c[i.split('-')[1]]}") for i in s["ids"]]
    elif a[:1] == ["build"] and len(a) == 4 and a[2] == "--plugin": B.build(f, Path(a[3]).resolve())
    elif a[:1] == ["check"] and len(a) == 2: sys.exit(bool(check(f)))
    elif a[:1] == ["part"] and len(a) == 3: print("\n".join(f"{n} {r['model']} {B.state(f, n)}" for n, r in read_303(f / "map.json").items() if r["part"] == int(a[2])))
    elif a[:1] in (["session"], ["again"], ["next"]) and len(a) == 3: {"session": B.session, "again": B.again, "next": B.advance}[a[0]](f, a[2])
    else: sys.exit(__doc__)


if __name__ == "__main__": main()
