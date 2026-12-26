"""Applies conditions 1 to 7 of plan.md to the file that probe.py wrote. python3 judge.py <out.jsonl>, for 330 and, with the same limits, 331. Something missing is a NO."""
import json, statistics, sys
from math import comb
R = [json.loads(x) for x in open(sys.argv[1], encoding="utf-8")]; held = []
S = {}; key = lambda x: (x["set"], x["kind"], x["topic"], x["note"], x["typed"])
for x in R:
    if x["part"] == "search": S.setdefault((x["notes"], x["screen"]), {"r": [], "v": []})[x["arm"]].append(x)
T = {a: [x for x in R if x["part"] == "task" and x["arm"] == a] for a in "rv"}
whole = len(S) == 4 and all([key(x) for x in c["r"]] == [key(x) for x in c["v"]] and len(c["r"]) > (1700 if {x["set"] for x in c["r"]} <= {"245", "262"} else 2500) for c in S.values()) and all(len(T[a]) == 60 for a in "rv")


def say(n, good, text): held.append(bool(good and whole)); print(f"condition {n}: {'yes' if held[-1] else 'NO'}, {text}")


if not whole: print("the file is not whole")
print(f"{'':22}{'kind':16}{'of':>5}{'r seen':>8}{'v seen':>8}{'r there':>9}{'v there':>9}")
for (n, sc), c in sorted(S.items()):
    for k in dict.fromkeys(x["kind"] for x in c["r"]):
        r, v = ([x for x in c[a] if x["kind"] == k] for a in "rv"); print(f"{n} notes, {sc:11}{k:16}{len(r):5}{sum(x['seen'] for x in r):8}{sum(x['seen'] for x in v):8}{sum(x['there'] for x in r):9}{sum(x['there'] for x in v):9}")
one, good = [], True
for (n, sc), c in sorted(S.items()):
    p = [(a["seen"], b["seen"]) for a, b in zip(c["r"], c["v"]) if a["kind"] == "own words"]; up, down = p.count((False, True)), p.count((True, False))
    chance = sum(comb(up + down, k) for k in range(up, up + down + 1)) / 2 ** (up + down); s = sum(b for _, b in p); good &= bool(p) and s >= .8 * len(p) and chance <= .01; one.append(f"{n} {sc} {sum(a for a, _ in p)} -> {s} of {len(p)}, p = {chance:.1g}")
say(1, good, "own words, note on the screen: " + "; ".join(one))
pairs = [(a, b) for c in S.values() for a, b in zip(c["r"], c["v"])]
lost = [b["typed"] for a, b in pairs if a["shown"] and (a["shown"], a["there"], a["seen"]) != (b["shown"], b["there"], b["seen"])]; say(2, not lost, f"searches that find something in r and give another result in v: {len(lost)} of {sum(bool(a['shown']) for a, _ in pairs)} {lost[:5]}")
no = [sum(x["shown"] > 0 for x in c["v"] if x["kind"] == "nowhere") for c in S.values()]; say(3, max(no, default=9) <= 3, f"searches with a word that is in no note and still show something in v, each of 180: {no}")
new = [b["shown"] for a, b in pairs if not a["shown"] and b["shown"] and a["kind"] not in ("short word", "small words")] or [99]; say(4, statistics.median(new) <= 3 and max(new) <= 12, f"notes shown where r shows none: median {statistics.median(new)}, most {max(new)}")
wrong = [x["why"] for a in "rv" for x in T[a] if x["why"].startswith("wrong")]; done = {a: sum(x["done"] for x in T[a]) for a in "rv"}; same = next((x for x in R if x["part"] == "typing"), {"same": 0, "of": 1})
say(5, done["v"] >= 54 and not wrong and same["same"] == same["of"], f"found, changed or removed, and right in the files: r {done['r']}, v {done['v']} of 60; wrong files {len(wrong)}; typed key by key gives the same in {same['same']} of {same['of']}")
ms = {(sc, w): [statistics.median(x["ms"] for x in R if x["part"] == "time" and (x["arm"], x["screen"], x["typed"]) == (a, sc, w)) for a in "rv"] for sc in ("desktop", "phone") for w in ("service", "service before")}
say(6, all(v - r <= 15 for r, v in ms.values()), "one input, median ms: " + "; ".join(f"{sc} '{w}' {r:.0f} -> {v:.0f}" for (sc, w), (r, v) in ms.items()))
bad = [b["typed"] for _, b in pairs if b["wrong"]]; few = [(a, b) for a, b in pairs if a["kind"] == "short word" and not a["shown"]]; many = [b["shown"] for _, b in few] or [99]; right = sum(b["there"] for _, b in few)
say(7, not bad and few and right >= .95 * len(few) and statistics.median(many) <= 3 and sum(n > 12 for n in many) <= .05 * len(many), f"short words: {len(bad)} searches show a note that has the short word only inside another one {bad[:5]}; where r shows nothing, v has the note in {right} of {len(few)}, notes shown: median {statistics.median(many)}, most {max(many)}, more than 12 in {sum(n > 12 for n in many)}")
small = {a: [x["shown"] for c in S.values() for x in c[a] if x["kind"] == "small words"] or [0] for a in "rv"}; print("no condition: small words alone, notes shown: " + "; ".join(f"{a} median {statistics.median(n)}, most {max(n)}" for a, n in small.items()))
none = [b for _, b in pairs if b["kind"] == "any words" and b["shown"]]; print(f"no condition: any words, v shows only other notes in {sum(not b['there'] for b in none)} of the {len(none)} searches where it shows something")
print("1 TO 7 HOLD" if all(held) else "FAILED")
