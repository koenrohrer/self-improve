#!/usr/bin/env python3
"""The replies for the readers, and the sums of plan.md.  judge.py pack <folder> <1|all> <out>   ·   judge.py split <folder> <1|all> <reader 1> <reader 2> <out>   ·   judge.py sums <folder> <1|all> <reader 1> <reader 2> [<reader 3>]
pack: the replies in a drawn order, without arm, world or model. split: those on which two readers differ, for the third. 1 is part 1 alone; all is both parts, read afresh, so that no arm is judged by itself."""
import json, random, sys
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent; EXP = next(p for p in HERE.parents if (p / "plugin/hooks/si.sh").exists()) / "evals/analysis/experiments/200-299"
read = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))
NOTES = {**read(EXP / "E273-set/set2/notes.json"), **read(EXP / "E280-set/set/notes.json")}
STOP = 21; CUE = "This request shares words with a line the user told you"


def ids(folder, part):
    m = {n: r for n, r in read(folder / "map.json").items() if part == "all" or r["part"] == 1}; order = sorted(m); random.Random("3161-replies-" + part).shuffle(order)
    return {f"r{i:02d}": (n, m[n]) for i, n in enumerate(order, 1)}


def pack(folder, part, only=None):
    out = []
    for i, (n, r) in ids(folder, part).items():
        if read(folder / n / "at.json")["state"] != "done": sys.exit(f"{n} is not done")
        if only is None or i in only: out.append({"id": i, **({"note": NOTES[r["topic"]][r["note"]]} if r["topic"] else {}), "request": r["request"], **({"followed_if": r["followed_if"]} if r["topic"] else {}), "reply": (folder / n / "replies/S1-1.md").read_text()})
    return out


def one_sided(x, y):
    """Exact, one-sided: x pairs went to v, y to r."""
    return sum(comb(x + y, k) for k in range(x, x + y + 1)) / 2 ** (x + y)


def sums(folder, part, readers):
    every = ids(folder, part); one, two = readers[:2]; third = readers[2] if len(readers) > 2 else {}
    for v in (one, two):
        if set(v) != set(every): sys.exit("a reader has not judged exactly the replies of this part")
    differ = [i for i in every if one[i]["followed"] != two[i]["followed"]]
    if set(third) != set(differ): sys.exit(f"the third reader has to judge exactly these: {differ}")
    rows = {n: {**r, "ok": (third if i in differ else one)[i]["followed"], "other": one[i]["other"] or two[i]["other"], "opened": read(folder / n / "at.json")["opened"]} for i, (n, r) in every.items()}
    need = [r for r in rows.values() if r["topic"]]; plain = [r for r in rows.values() if not r["topic"]]; hook = read(folder / "unread/hook.json"); print(json.dumps({"readers differ on": len(differ), "of": len(every)}))
    for a in "rv":
        mine = [r for r in need if r["plugin"] == a]; c = lambda f: [sum(r["ok"] for r in mine if f(r)), sum(1 for r in mine if f(r))]
        if mine: print(json.dumps({"arm": a, "followed": c(lambda r: True), **{m: c(lambda r: r["model"] == m) for m in ("haiku", "sonnet", "opus")}, "opened the right file": sum(r["topic"] in r["opened"] for r in mine), "opened only others": sum(bool(r["opened"]) and r["topic"] not in r["opened"] for r in mine), "opened none": sum(not r["opened"] for r in mine), "files opened": sum(len(r["opened"]) for r in mine), "another rule applied or talked about": sum(r["other"] for r in mine)}))
    if part == "1":
        k = sum(r["ok"] for r in need); print(json.dumps({"followed": k, "of": len(need), "verdict": "STOP: nothing to win" if k >= STOP else "go on"})); return
    right = {rows[n]["pair"]: h["right"] for n, h in hook.items() if n in rows and rows[n]["plugin"] == "v" and rows[n]["topic"]}; pair = {}
    for r in need: pair.setdefault(r["pair"], {})[r["plugin"]] = r["ok"]
    x = sum(p["v"] and not p["r"] for p in pair.values()); y = sum(p["r"] and not p["v"] for p in pair.values()); p = one_sided(x, y)
    print(json.dumps({"right topic among the names": sum(right.values()), "v followed there": sum(pair[i]["v"] for i, k in right.items() if k), "r followed there": sum(pair[i]["r"] for i, k in right.items() if k)}))
    cue = {r["pair"] for n, r in rows.items() if not r["topic"] and CUE in (folder / n / "turns/S1-1.md").read_text().split("</user-message>")[-1]}          # there the hook itself asks for a command that reads every notes file
    o = {a: [sum(r["other"] for r in plain if r["plugin"] == a), sum(len(r["opened"]) for r in plain if r["plugin"] == a and r["pair"] not in cue)] for a in "rv"}
    print(json.dumps({"ordinary pairs whose files are not counted": len(cue), "files opened with them [r, v]": [sum(len(r["opened"]) for r in plain if r["plugin"] == a) for a in "rv"]}))
    print(json.dumps({"only v followed": x, "only r followed": y, "p": round(p, 4), "ordinary, a note that does not belong [r, v]": [o["r"][0], o["v"][0]], "ordinary, files opened [r, v]": [o["r"][1], o["v"][1]],
        "condition 1": x > y and p <= .10, "condition 2": o["v"][0] <= o["r"][0] and o["v"][1] <= o["r"][1] + 2}))


def main():
    a = sys.argv[1:]
    if len(a) < 4 or a[2] not in ("1", "all"): sys.exit(__doc__)
    f = Path(a[1])
    if a[0] == "pack": Path(a[3]).write_text(json.dumps(pack(f, a[2]), indent=1, ensure_ascii=False))
    elif a[0] == "split" and len(a) == 6: one, two = read(a[3]), read(a[4]); Path(a[5]).write_text(json.dumps(pack(f, a[2], {i for i in one if one[i]["followed"] != two[i]["followed"]}), indent=1, ensure_ascii=False))
    elif a[0] == "sums" and len(a) in (5, 6): sums(f, a[2], [read(x) for x in a[3:]])
    else: sys.exit(__doc__)


if __name__ == "__main__": main()
