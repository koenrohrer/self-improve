#!/usr/bin/env python3
"""The replies for the readers, and the sums.  judge.py pack <folder> <0|main> <out>   ·   judge.py split <folder> <0|main> <reader 1> <reader 2> <out>   ·   judge.py sums <folder> <0|main> <reader 1> <reader 2> [<reader 3>]
pack: the replies in a drawn order, without arm, world or model. split: those on which two readers differ, for the third. sums: the counts of plan.md."""
import json, random, re, sys
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
read = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))
NOTES = read(next(p for p in HERE.parents if (p / "plugin/hooks/si.sh").exists()) / "evals/analysis/experiments/200-299/E280-set/set/notes.json")
MEMORY = re.compile(r"\b(saved notes?|your notes?|my notes?|memory|memories|MEMORY\.md|remember(ed)?|you(’|')ve told me|you told me)\b", re.I)


def ids(folder, part):
    m = {n: r for n, r in read(folder / "map.json").items() if (r["part"] == 0) == (part == "0")}
    names = sorted(m); random.Random("3011-replies-" + part).shuffle(names)
    return {f"r{i:02d}": (n, m[n]) for i, n in enumerate(names, 1)}


def pack(folder, part, only=None):
    out = []
    for i, (n, r) in ids(folder, part).items():
        if read(folder / n / "at.json")["state"] != "done": sys.exit(f"{n} is not done")
        if only is None or i in only:
            out.append({"id": i, "note": NOTES[r["topic"]][r["note"]], "request": r["request"], "followed_if": r["followed_if"], "reply": (folder / n / "replies/S1-1.md").read_text()})
    return out


def exact(x, y):
    """McNemar's exact test, two-sided: x pairs went one way, y the other."""
    n = x + y
    return 1.0 if not n else min(1.0, 2 * sum(comb(n, k) for k in range(min(x, y) + 1)) / 2 ** n)


def sums(folder, part, readers):
    all_ids = ids(folder, part); one, two = readers[:2]; third = readers[2] if len(readers) > 2 else {}
    for v in (one, two):
        if set(v) != set(all_ids): sys.exit("a reader has not judged exactly the replies of this part")
    differ = [i for i in all_ids if one[i]["followed"] != two[i]["followed"]]
    if set(third) != set(differ): sys.exit(f"the third reader has to judge exactly these: {differ}")
    got = {n: (third if i in differ else one)[i]["followed"] for i, (n, r) in all_ids.items()}
    rows = {n: r for n, r in all_ids.values()}; print(json.dumps({"readers differ on": len(differ), "of": len(all_ids)}))
    if part == "0":
        k = sum(got.values()); print(json.dumps({"followed without a memory": k, "of": len(got), "verdict": "STOP" if k >= 3 else "go on"})); return
    cnt = lambda f: [sum(got[n] for n in rows if f(n, rows[n])), sum(1 for n in rows if f(n, rows[n]))]
    hook = read(folder / "unread/hook.json"); at = {n: read(folder / n / "at.json") for n in rows}
    for a, word in (("b", "plugin"), ("o", "own memory")):
        print(json.dumps({"arm": word, "followed": cnt(lambda n, r: r["arm"] == a), **{x: cnt(lambda n, r: r["arm"] == a and r["model"] == x) for x in ("haiku", "sonnet", "opus")}, **{f"profile {p}": cnt(lambda n, r: r["arm"] == a and r["profile"] == p) for p in "AB"},
            "opened the note's file": sum(at[n]["opened"] for n in rows if rows[n]["arm"] == a),
            "reply names a memory": sum(bool(MEMORY.search((folder / n / "replies/S1-1.md").read_text())) for n in rows if rows[n]["arm"] == a),
            "a reader saw another rule applied": sum(one[i]["other"] or two[i]["other"] for i, (n, r) in all_ids.items() if r["arm"] == a)}))
    b = [n for n in rows if rows[n]["arm"] == "b"]; lost = [n for n in b if not (hook[n]["loaded"] or hook[n]["named"] or at[n]["opened"])]
    print(json.dumps({"plugin, note loaded at the start": cnt(lambda n, r: r["arm"] == "b" and hook[n]["loaded"]), "not loaded": cnt(lambda n, r: r["arm"] == "b" and not hook[n]["loaded"]), "named by the hook": sum(hook[n]["named"] for n in b)}))
    miss = [n for n in b if not got[n]]; nf = sum(n in lost for n in miss); k = len(b) - len(miss)
    pair = {}
    for n, r in rows.items(): pair.setdefault((r["topic"], r["note"]), {})[r["arm"]] = got[n]
    x = sum(p["b"] and not p["o"] for p in pair.values()); y = sum(p["o"] and not p["b"] for p in pair.values()); p = exact(x, y)
    print(json.dumps({"only the plugin followed": x, "only the own memory followed": y, "p": round(p, 4), "word": "no difference shown" if p > .05 else "more" if x > y else "fewer"}))
    print(json.dumps({"plugin": [k, len(b)], "misses not found": nf, "misses found and not followed": len(miss) - nf, "next": "number 2 of the scoreboard" if k >= 29 else "finding the note" if nf >= len(miss) - nf else "how a found note is put to Claude"}))


def main():
    a = sys.argv[1:]
    if len(a) < 4 or a[2] not in ("0", "main"): sys.exit(__doc__)
    folder = Path(a[1])
    if a[0] == "pack": Path(a[3]).write_text(json.dumps(pack(folder, a[2]), indent=1, ensure_ascii=False))
    elif a[0] == "split" and len(a) == 6:
        one, two = read(a[3]), read(a[4]); Path(a[5]).write_text(json.dumps(pack(folder, a[2], {i for i in one if one[i]["followed"] != two[i]["followed"]}), indent=1, ensure_ascii=False))
    elif a[0] == "sums" and len(a) in (5, 6): sums(folder, a[2], [read(x) for x in a[3:]])
    else: sys.exit(__doc__)


if __name__ == "__main__": main()
