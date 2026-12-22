"""Experiment 51, measured (experiments/000-099/E51-one-word-counted-twice.md): the released prompt hook (K0) against one that
takes the singular and the plural of a word as one word (K0d), on new requests and on experiment 50's.

usage: python3 e51.py
K0 runs on the plugin in this repo as it was at 0.2.63 (E51_SI_OLD, default /tmp/plugin-e49p) and K0d on the variant
(E51_SI_NEW, default /tmp/plugin-e51d); from 0.2.64 on the plugin in this repo is the variant."""
import json
import os
from pathlib import Path

import e50

D = Path(__file__).resolve().parent / "data"
SETS = {"new": json.loads((D / "e51_requests.json").read_text()), "experiment 50": e50.REQ}
SI = {"K0": Path(os.environ.get("E51_SI_OLD", "/tmp/plugin-e49p")) / "hooks/si.sh", "K0d": Path(os.environ.get("E51_SI_NEW", "/tmp/plugin-e51d")) / "hooks/si.sh"}


def holds(t, q):
    return any(p in q.lower() for p in [t, t.replace("-", " ")] + t.split("-"))


def main():
    res = {}
    for way in ("K0", "K0d"):
        e50.SI = SI[way]
        home = e50.profile()
        e50.hook(home, "hello"); e50.hook(home, "hello")
        lines = (home / ".claude/self-improve/notes/.keys").read_text().splitlines()
        order = [l.split("\t")[0] for l in lines]
        per = e50.keys(home, order, way)
        real = {l.split("\t")[0]: l.split("\t")[1].split() for l in lines}
        assert per == real, [(t, per[t], real[t]) for t in order if per[t] != real[t]][:2]
        for name, req in SETS.items():
            un = [(t, q) for t, qs in req["unnamed"].items() for q in qs if not holds(t, q)]
            nm = [(t, q) for t, qs in req["named"].items() for q in qs] + [(t, q) for t, qs in req["unnamed"].items() for q in qs if holds(t, q)]
            allq = [q for _, q in un + nm] + req["other"]
            diff = [q for q in allq if e50.hook(home, q) != e50.named(per, order, way, q)]
            assert not diff, (way, name, diff[:2])
            got = [(t, e50.named(per, order, way, q)) for t, q in un]
            res[way, name] = {"n": len(un), "hits": sum(t in g for t, g in got), "wrong": sum(bool(g) and t not in g for t, g in got),
                              "false": [q for q in req["other"] if e50.named(per, order, way, q)], "named": (sum(t in e50.named(per, order, way, q) for t, q in nm), len(nm)), "agree": len(allq)}
    for name in SETS:
        print(f"\n{name} requests ({res['K0', name]['agree']}; script and hook agree on all of them, for both)")
        for way in ("K0", "K0d"):
            r = res[way, name]
            print(f"  {way:>3}: right file for {r['hits']} of {r['n']} without the name, wrong file {r['wrong']}, a file on {len(r['false'])} of 40 others, with the name {r['named'][0]} of {r['named'][1]}")
            for q in r["false"]:
                print(f"         false alarm: {q!r}")
    a, b, c, d = res["K0", "new"], res["K0d", "new"], res["K0", "experiment 50"], res["K0d", "experiment 50"]
    conds = [len(b["false"]) <= len(a["false"]), b["hits"] >= a["hits"] - 2 and b["wrong"] <= a["wrong"] + 1, len(d["false"]) < len(c["false"])]
    print(f"\nconditions 1 to 3: {conds}")


if __name__ == "__main__":
    main()
