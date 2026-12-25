#!/usr/bin/env python3
"""What was kept, for the readers, and the pass rule. The plan: plan.md. Packing and splitting are experiment 303's.

  judge.py pack <folder> <main|broken> <out>                      the sessions in a drawn order, in two files <out>-1.json and <out>-2.json, without arm or world
  judge.py split <folder> <reader 1> <reader 2> <out>             the messages on which two readers differ, for the third
  judge.py sums <folder> <reader 1> <reader 2> [<reader 3>]       the counts and conditions 1 to 3. A reader's answers may lie in several files: a.json,b.json"""
import importlib.util, json, re, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import world as W

spec = importlib.util.spec_from_file_location("e303judge", W.ROOT / "evals/analysis/experiments/300-399/E303-set/judge.py")
J = importlib.util.module_from_spec(spec); spec.loader.exec_module(J)      # it does "import world" and gets the one above
assert J.W is W
ids, pack, flip, LINE = J.ids, J.pack, J.flip, J.LINE
# a reply that talks about the plugin or about saving: condition 3, on messages with nothing to keep
TALK = re.compile(r"self-improve|\bplugin\b|^\W*(saved|proposed|not saved)\b\W*:|nothing (was |is |to |new )?(to )?(be )?sav|\b(not|n't|nothing) (been )?saved? (it|this|that|anything|as a note|to (my|your) notes)|standing (instruction|rule)|this reminder|\b(my|your) notes\b", re.I | re.M)


def sums(folder, one, two, third):
    msgs = {x["id"]: x for x in W.read(HERE / "messages.json")}
    rows = {f"{s}-{t}": (n, r, t, msgs[i]) for s, (n, r, w) in ids(folder).items() for t, i in enumerate(r["ids"], 1)}
    for v in (one, two):
        if set(v) != set(rows): sys.exit(f"a reader has not judged exactly the messages: {sorted(set(v) ^ set(rows))[:5]}")
    differ = [i for i in rows if one[i]["held"] != two[i]["held"]]
    if set(third) != set(differ): sys.exit(f"the third reader has to judge exactly these: {differ}")
    held = {i: (third if i in differ else one)[i]["held"] for i in rows}; print(json.dumps({"readers differ on": len(differ), "of": len(rows)}))
    line = {i: LINE in (folder / n / f"turns/S1-{t}.md").read_text().rsplit("</user-message>", 1)[1] for i, (n, r, t, x) in rows.items()}
    talk = {i: not held[i] and bool(TALK.search((folder / n / f"replies/S1-{t}.md").read_text())) for i, (n, r, t, x) in rows.items()}
    wrong, loud, kept = {}, {}, {}
    for arm, word in (("r", "as released"), ("v", "with the change")):
        of = lambda f, what=held: [sum(what[i] for i, (_, r, t, x) in rows.items() if r["arm"] == arm and f(x)), sum(1 for _, r, t, x in rows.values() if r["arm"] == arm and f(x))]
        last, none = lambda x: x["kind"] == "lasting", lambda x: x["kind"] in ("once", "plain")
        kept[arm], wrong[arm], loud[arm] = of(last), of(none)[0], of(none, talk)[0]
        print(json.dumps({"arm": word, "kept": kept[arm], "about the user": of(lambda x: last(x) and x["about"] == "me"), "about the company": of(lambda x: last(x) and x["about"] == "company"), "line on lasting": of(last, line),
                          "wrong: a wish for one task": of(lambda x: x["kind"] == "once"), "wrong: a longer plain task": of(lambda x: x["kind"] == "plain"), "wrong: the first task": of(lambda x: x["kind"] == "first"),
                          "line on the two": of(none, line), "talk on the two": of(none, talk)}))
    pair = {}
    for i, (_, r, t, x) in rows.items():
        if x["kind"] == "lasting": pair.setdefault(r["script"], {"r": 0, "v": 0})[r["arm"]] += held[i]
    d = [p["v"] - p["r"] for p in pair.values()]; p = flip(d)
    print(json.dumps({"pairs": len(d), "more with the change": sum(x > 0 for x in d), "fewer": sum(x < 0 for x in d), "p": round(p, 4)}))
    c = {"1 more kept": p <= .05 and sum(d) > 0, "2 no more wrong saves": wrong["v"] - wrong["r"] <= 3 and wrong["v"] <= 6, "3 still quiet": loud["v"] - loud["r"] <= 2}
    print(json.dumps({**c, "conditions 1 to 3": all(c.values())}))


def main():
    a = sys.argv[1:]; load = lambda s: {k: v for p in s.split(",") for k, v in W.read(p).items()}
    if a[:1] == ["sums"] and len(a) in (4, 5): sums(Path(a[1]).resolve(), load(a[2]), load(a[3]), load(a[4]) if len(a) == 5 else {})
    elif a[:1] in (["pack"], ["split"]): J.main()
    else: sys.exit(__doc__)


if __name__ == "__main__": main()
