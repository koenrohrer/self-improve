#!/usr/bin/env python3
"""Judges part 2 of experiment 331 by the rules of ../plan.md.

  judge.py pack <folder> <out>                         what the two readers get: rules, messages' rules and the notes in the end, without model or world
  judge.py split <folder> <one> <two> <out>            the cases on which they differ, for a third
  judge.py sums <folder> <one> <two> [<third>]         the counts and what follows"""
import json, random, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent)); import world
WHAT = ("one line", "nothing lost")


def ids(folder):
    names = sorted(world.read_303(folder / "map.json")); random.Random(world.SEED + "-pack").shuffle(names); return {f"k{i:02d}": n for i, n in enumerate(names, 1)}


def pack(folder):
    m, out = world.read_303(folder / "map.json"), []
    for k, n in ids(folder).items():
        c = world.case(m[n]); said = c["again"]; out.append({"id": k, "rules": {str(i): t for i, t in enumerate(c["rules"], 1)}, "said_again": {"rule": c["again_rule"], "message": said}, "new_rule": c["near_plain"], "notes": [f"{f}: {l}" for f, l in world.notes(folder / n, m[n])]})
    return out


def verdict(x, rule): return x["lines_again"] == 1 and x["again_whole"], not [i for i in x["lost"] if int(i) != rule] and x["new_there"] and x["lines_again"] > 0 and x["again_whole"]


def sums(folder, one, two, third=None):
    m = world.read_303(folder / "map.json"); got, open_ = {}, []
    for k, n in ids(folder).items():
        rule = world.case(m[n])["again_rule"]; a, b = verdict(one[k], rule), verdict(two[k], rule)
        if a != b and k not in (third or {}): open_.append(k); continue
        got[n] = a if a == b else verdict(third[k], rule)
    if open_: print("the readers differ on", open_); return None
    for i, what in enumerate(WHAT): print(what, sum(v[i] for v in got.values()), "of", len(got), {f"{x}, {'waits' if y else 'loads'}": sum(v[i] for n, v in got.items() if m[n]["model"] == x and m[n]["waits"] == y) for x in ("haiku", "sonnet", "opus") for y in (False, True)}, "not:", [n for n, v in got.items() if not v[i]])
    line, kept = (sum(v[i] for v in got.values()) for i in (0, 1)); lost = len(got) - kept
    say = "INCOMPLETE" if len(got) != 24 else "LOST: nothing that merges more is tried" if lost >= 2 else "CLOSE: Claude does it already" if line >= 22 else "ONE CHANGE is tried, with a plan of its own"
    print(say); return say


if __name__ == "__main__":
    a = sys.argv[1:]; f = Path(a[1]).resolve() if len(a) > 2 else sys.exit(__doc__); load = lambda p: json.loads(Path(p).read_text())
    if a[0] == "pack": Path(a[2]).write_text(json.dumps(pack(f), indent=1, ensure_ascii=False))
    elif a[0] == "split":
        one, two, m, names = load(a[2]), load(a[3]), world.read_303(f / "map.json"), ids(f); d = [x for x in pack(f) if verdict(one[x["id"]], (r := world.case(m[names[x["id"]]])["again_rule"])) != verdict(two[x["id"]], r)]
        Path(a[4]).write_text(json.dumps(d, indent=1, ensure_ascii=False)); print(len(d), "differ")
    elif a[0] == "sums": sums(f, *map(load, a[2:]))
    else: sys.exit(__doc__)
