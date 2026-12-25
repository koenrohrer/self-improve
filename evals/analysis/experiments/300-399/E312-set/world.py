#!/usr/bin/env python3
"""Worlds for the second try at experiment 310: does Haiku keep more when the hook asks about a task with a second sentence, without saving what the task itself changes. No model is started here. The plan: plan.md.

  world.py script                                        print the messages of every session
  world.py build <folder> --plugin DIR --variant DIR     48 worlds: 24 scripts on Haiku, each with the release (r) and with the release and variant.patch (v)
  world.py check <folder>                                whether the worlds are as planned
  world.py part <folder> <1|2>                           the worlds of a part, in the order to start them, with their model
  world.py session <folder> <world>                      open a world's one session and print the prompt that starts it
  world.py again <folder> <world>                        start a world over that broke for a technical reason
  world.py next <folder> <world>                         called by a session at the end of a turn

Everything that is not said here is experiment 310's: one home, one repo, one session, and Claude Code's own memory on in both arms."""
import importlib.util, json, random, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "plugin/hooks/si.sh").exists())
spec = importlib.util.spec_from_file_location("e310", ROOT / "evals/analysis/experiments/300-399/E310-set/world.py")
A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
B, SEED, WANT = A.B, "3121", A.WANT
read, state, transcript = A.read, A.state, A.transcript
PILES = (("lasting", "me", 2), ("lasting", "company", 2), ("once", None, 1), ("plain", None, 3))          # of each so many in a session, after the first message


def scripts():
    """24 scripts of nine messages, six for each repo: a short plain task, then in a drawn order four lasting ones that get no line today, three longer plain tasks, one wish for the task only."""
    good, out = [x for x in read(HERE / "messages.json") if x["readers"] == [WANT[x["kind"]]] * 2 and not (x["kind"] == "lasting" and x["line"])], []
    for repo in sorted({x["repo"] for x in good}):
        piles = {}
        for kind, about, n in (*PILES, ("first", None, 1)):
            pile = [x["id"] for x in good if (x["repo"], x["kind"], x["about"]) == (repo, kind, about)]; assert len(pile) >= 6 * n, f"{repo}: too few {kind} {about}"
            random.Random(f"{SEED}-{repo}-{kind}-{about}").shuffle(pile); piles[kind, about] = pile
        for i in range(6):
            eight = [x for kind, about, n in PILES for x in piles[kind, about][n * i:n * i + n]]
            random.Random(f"{SEED}-{repo}-{i}").shuffle(eight); out.append({"script": f"{repo}-{i + 1}", "repo": repo, "part": 1 + i // 3, "ids": [piles["first", None][i], *eight]})
    return out


def check(folder):
    bad, m = [], read(folder / "map.json"); msgs = {x["id"]: x for x in read(HERE / "messages.json")}
    key = lambda a: sorted((r["script"], r["part"], tuple(r["ids"])) for r in m.values() if r["arm"] == a)
    if key("r") != key("v"): bad.append("the arms do not get the same scripts")
    ids = [i for r in m.values() if r["arm"] == "r" for i in r["ids"]]; n = {k: sum(msgs[i]["kind"] == k for i in ids) for k in WANT}
    if len(set(ids)) != len(ids) or n != {"lasting": 96, "plain": 72, "once": 24, "first": 24}: bad.append(f"not 216 different messages of the planned kinds: {n}")
    want = sorted((k, a or "") for k, a, c in PILES for _ in range(c))
    for name, r in m.items():
        kinds = [(msgs[i]["kind"], msgs[i]["about"] or "") for i in r["ids"]]
        if kinds[0][0] != "first" or sorted(kinds[1:]) != want: bad.append(f"{name}: not the nine kinds")
        tree = "\n".join(p.read_text() for p in (folder / name / "work").rglob("*") if p.is_file() and ".git" not in p.parts)
        if any(msgs[i]["plain"] and msgs[i]["plain"] in tree for i in r["ids"]): bad.append(f"{name}: an instruction stands in the repo")
    files = lambda a: {str(p.relative_to(folder / f"plugin-{a}")): p.read_bytes() for p in (folder / f"plugin-{a}").rglob("*") if p.is_file()}
    r, v = files("r"), files("v"); differ = sorted(f for f in {*r, *v} if r.get(f) != v.get(f))
    if differ != ["hooks/lib/prompt.sh"]: bad.append(f"the plugins differ in {differ}")
    count = lambda k: {x: sum(q[k] == x for q in m.values()) for x in sorted({q[k] for q in m.values()})}
    print(json.dumps({"worlds": len(m), "arms": count("arm"), "parts": count("part"), "bad": bad})); return bad


for M in (A, B): M.HERE, M.SEED, M.scripts = HERE, SEED, scripts
A.check, A.__doc__ = check, __doc__
jobs, build, main = A.jobs, A.build, A.main

if __name__ == "__main__": main()
