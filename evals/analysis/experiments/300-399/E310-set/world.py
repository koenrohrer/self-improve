#!/usr/bin/env python3
"""Worlds for the question whether Haiku keeps more when the hook asks about a task with a second sentence. No model is started here. The plan: plan.md.

  world.py script                                        print the messages of every session
  world.py build <folder> --plugin DIR --variant DIR     72 worlds: 36 scripts on Haiku, each with the release (r) and with the release and variant.patch (v)
  world.py check <folder>                                whether the worlds are as planned
  world.py part <folder> <1|2|3>                         the worlds of a part, in the order to start them, with their model
  world.py session <folder> <world>                      open a world's one session and print the prompt that starts it
  world.py again <folder> <world>                        start a world over that broke for a technical reason
  world.py next <folder> <world>                         called by a session at the end of a turn

Everything that is not said here is experiment 303's: one home, one repo, one session, and Claude Code's own memory on in both arms."""
import importlib.util, json, random, shutil, sys, types
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "plugin/hooks/si.sh").exists())
spec = importlib.util.spec_from_file_location("e303", ROOT / "evals/analysis/experiments/300-399/E303-set/world.py")
B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
SEED, WANT = "3041", {"lasting": "lasting", "once": "once", "plain": "nothing", "first": "nothing"}
read, state, transcript = B.read, B.state, B.transcript


def scripts():
    """36 scripts of seven messages, nine for each repo: a short plain task, then in a drawn order four lasting ones that get no line today, one wish for the task only, one longer plain task."""
    good, out = [x for x in read(HERE / "messages.json") if x["readers"] == [WANT[x["kind"]]] * 2 and not (x["kind"] == "lasting" and x["line"])], []
    for repo in sorted({x["repo"] for x in good}):
        piles = {}
        for kind, about, n in (("lasting", "me", 18), ("lasting", "company", 18), ("once", None, 9), ("plain", None, 9), ("first", None, 9)):
            pile = [x["id"] for x in good if (x["repo"], x["kind"], x["about"]) == (repo, kind, about)]; assert len(pile) >= n, f"{repo}: too few {kind} {about}"
            random.Random(f"{SEED}-{repo}-{kind}-{about}").shuffle(pile); piles[about or kind] = pile
        for i in range(9):
            six = piles["me"][2 * i:2 * i + 2] + piles["company"][2 * i:2 * i + 2] + [piles["once"][i], piles["plain"][i]]
            random.Random(f"{SEED}-{repo}-{i}").shuffle(six); out.append({"script": f"{repo}-{i + 1}", "repo": repo, "part": 1 + i // 3, "ids": [piles["first"][i], *six]})
    return out


def jobs():
    rows = [{**s, "model": "haiku", "arm": a} for s in scripts() for a in "rv"]
    random.Random(f"{SEED}-worlds").shuffle(rows)
    return {f"w{i:02d}": r for i, r in enumerate(rows, 1)}


def make(folder, name, r): make_303(folder, name, {**r, "arm": "b"})      # both arms have the plugin in auto mode


def bind(folder, name):
    r = bind_303(folder, name)
    # experiment 224 copies the plugin from <folder>/plugin; here each arm has its own
    B.E.shutil = types.SimpleNamespace(**{**vars(shutil), "copytree": lambda src, *a, **k: shutil.copytree(folder / f"plugin-{r['arm']}" if src == folder / "plugin" else src, *a, **k)})
    return r


make_303, bind_303 = B.make, B.bind
B.HERE, B.SEED, B.make, B.bind, B.LETTER = HERE, SEED, make, bind, {"r": "b", "v": "b"}


def build(folder, plugin, variant):
    if folder.exists() and any(folder.iterdir()): sys.exit(f"{folder} is not empty: give a new folder")
    for a, d in (("r", plugin), ("v", variant)): shutil.copytree(d, folder / f"plugin-{a}", ignore=shutil.ignore_patterns(".git", "*.plugin"))
    m = jobs(); B.put(folder / "map.json", json.dumps(m, indent=1))
    for name, r in m.items(): make(folder, name, r)
    print(f"built {len(m)} worlds in {folder}")


def check(folder):
    bad, m = [], read(folder / "map.json"); msgs = {x["id"]: x for x in read(HERE / "messages.json")}
    key = lambda a: sorted((r["script"], r["part"], tuple(r["ids"])) for r in m.values() if r["arm"] == a)
    if key("r") != key("v"): bad.append("the arms do not get the same scripts")
    ids = [i for r in m.values() if r["arm"] == "r" for i in r["ids"]]
    if len(set(ids)) != len(ids) or sum(msgs[i]["kind"] == "lasting" for i in ids) != 144: bad.append("not 144 different lasting instructions")
    for name, r in m.items():
        kinds = [(msgs[i]["kind"], msgs[i]["about"] or "") for i in r["ids"]]; w = folder / name
        if kinds[0][0] != "first" or sorted(kinds[1:]) != sorted([("lasting", "me")] * 2 + [("lasting", "company")] * 2 + [("once", ""), ("plain", "")]): bad.append(f"{name}: not the seven kinds")
        tree = "\n".join(p.read_text() for p in (w / "work").rglob("*") if p.is_file() and ".git" not in p.parts)
        if any(msgs[i]["plain"] and msgs[i]["plain"] in tree for i in r["ids"]): bad.append(f"{name}: an instruction stands in the repo")
    files = lambda a: {str(p.relative_to(folder / f"plugin-{a}")): p.read_bytes() for p in (folder / f"plugin-{a}").rglob("*") if p.is_file()}
    r, v = files("r"), files("v"); differ = sorted(f for f in {*r, *v} if r.get(f) != v.get(f))
    if differ != ["hooks/lib/prompt.sh"]: bad.append(f"the plugins differ in {differ}")
    count = lambda k: {x: sum(q[k] == x for q in m.values()) for x in sorted({q[k] for q in m.values()})}
    print(json.dumps({"worlds": len(m), "arms": count("arm"), "parts": count("part"), "bad": bad})); return bad


def main():
    a = sys.argv[1:]; f = Path(a[1]).resolve() if len(a) > 1 else None
    if a == ["script"]:
        msgs = {x["id"]: x for x in read(HERE / "messages.json")}
        for s in scripts(): print(f"\n== {s['script']}, part {s['part']}"); [print(f"{msgs[i]['kind']:8}{msgs[i]['text']}") for i in s["ids"]]
    elif a[:1] == ["build"] and len(a) == 6 and (a[2], a[4]) == ("--plugin", "--variant"): build(f, Path(a[3]).resolve(), Path(a[5]).resolve())
    elif a[:1] == ["check"] and len(a) == 2: sys.exit(bool(check(f)))
    elif a[:1] == ["part"] and len(a) == 3: print("\n".join(f"{n} {r['model']} {state(f, n)}" for n, r in read(f / "map.json").items() if r["part"] == int(a[2])))
    elif a[:1] in (["session"], ["again"], ["next"]) and len(a) == 3: {"session": B.session, "again": B.again, "next": B.advance}[a[0]](f, a[2])
    else: sys.exit(__doc__)


if __name__ == "__main__": main()
