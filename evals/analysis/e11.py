"""Experiment 11, analysed as its plan says (experiments/000-099/E11-said-twice.md).

usage: python3 e11.py [--list]
Reads the 16 rounds e11-<source>-<arm>-<k> under SIM_BASE, and the look backs of experiment 7 for the instructions
said once. data/e11_by_hand.json holds what reading changed: {round: {"found": {plain form: true|false},
"one_offs_once": n, "one_offs_twice": n, "other_false": n}}; the three counts are by hand only."""
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "harness"))
from ledgers import show  # noqa: E402
from e1 import mcnemar  # noqa: E402
import e5  # noqa: E402
import e7  # noqa: E402
from rounds.r48 import rx  # noqa: E402

BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
DATA = Path(__file__).resolve().parent / "data"
HAND = json.loads((DATA / "e11_by_hand.json").read_text()) if (DATA / "e11_by_hand.json").exists() else {}
LOST = json.loads((DATA / "e9_lost.json").read_text())
SRC = {"e5": ("e5-base", "Haiku"), "e6": ("e6-without", "Sonnet")}


def main():
    drop = e5.overlapping()
    rows = []
    extra = {}
    for s, (name, model) in SRC.items():
        for k in "1234":
            info = LOST[name][f"s{k}"]
            lost = info["lost"] + info["lost_left_out"]
            old = BASE / f"e7-{s}-asis-{k}" / "replies/L1-1.md"
            once_reply = old.read_text() if old.exists() else ""
            once_hand = e7.HAND.get(f"e7-{s}-asis-{k}", {}).get("found", {})
            for arm in ("asis", "named"):
                rnd = f"e11-{s}-{arm}-{k}"
                f = BASE / rnd / "replies/L1-1.md"
                reply = f.read_text() if f.exists() else ""
                hand = HAND.get(rnd, {})
                for p in lost:
                    auto = bool(re.search(rx(p), reply, re.I | re.S))
                    rows.append(dict(model=model, arm=arm, key=p + s, plain=p, analysed=p not in drop, auto=auto, found=hand.get("found", {}).get(p, auto),
                                     once=once_hand.get(p, bool(re.search(rx(p), once_reply, re.I | re.S)))))
                e = extra.setdefault((model, arm), [0, 0, 0, 0])
                for i, key in enumerate(("one_offs_once", "one_offs_twice", "other_false")):
                    e[i] += hand.get(key, 0)
                e[3] += len(re.findall(r"^\s*(?:\*\*)?\d+[.)]", reply, re.M))
                if "--list" in sys.argv:
                    print(f"\n=== {rnd} ({model}); lost {len(lost)}")
                    for p in lost:
                        r = rows[-len(lost) + lost.index(p)]
                        print(f"   LOST{'' if r['analysed'] else ' (left out)'} auto-found={r['auto']} once-in-E7={r['once']}: {p}")
                    print("   --- reply:\n" + "\n".join("   | " + l[:250] for l in reply.strip().splitlines()))
    for label, pick in (("Haiku and Sonnet", lambda x: True), ("Haiku", lambda x: x["model"] == "Haiku"), ("Sonnet", lambda x: x["model"] == "Sonnet")):
        for scope, ok in (("of the analysis", lambda x: x["analysed"]), ("all", lambda x: True)):
            by = {a: {x["key"]: x for x in rows if pick(x) and ok(x) and x["arm"] == a} for a in ("asis", "named")}
            n = len(by["asis"])
            a, b = by["asis"], by["named"]
            more = sum(b[k]["found"] and not a[k]["found"] for k in a); less = sum(a[k]["found"] and not b[k]["found"] for k in a)
            up = sum(a[k]["found"] and not a[k]["once"] for k in a); down = sum(a[k]["once"] and not a[k]["found"] for k in a)
            print(f"{label}, {scope}: {n} lost; said once (E7) {show(sum(v['once'] for v in a.values()), n)}; twice, as it is {show(sum(v['found'] for v in a.values()), n)}; twice, named {show(sum(v['found'] for v in b.values()), n)}")
            print(f"      named against as it is: only named {more}, only as it is {less}, exact McNemar p = {mcnemar(more, less):.4f};  twice against once (as it is): only twice {up}, only once {down}, p = {mcnemar(up, down):.4f}")
    for (model, arm), (o1, o2, of, n) in sorted(extra.items()):
        print(f"{model} {arm}: findings listed {n}; exceptions said once proposed {o1} of 8 a model; exceptions said twice proposed {o2} of 8; other false {of}")


if __name__ == "__main__":
    main()
