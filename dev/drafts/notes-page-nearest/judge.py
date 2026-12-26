"""Applies conditions 1 to 7 of plan.md to the file that probe.py wrote. python3 judge.py <out.jsonl>. Something missing is a NO. A trial has other notes, so its verdict says only whether the numbers would do."""
import json, statistics, sys
from math import comb
R = [json.loads(x) for x in open(sys.argv[1], encoding="utf-8")]; held = []; S = {}; key = lambda x: (x["set"], x["kind"], x["topic"], x["note"], x["typed"])
for x in R:
    if x["part"] == "search": S.setdefault((x["home"], x["screen"]), {"r": [], "v": []})[x["arm"]].append(x)
T = {a: [x for x in R if x["part"] == "task" and x["arm"] == a] for a in "rv"}
whole = len(S) == 6 and all([key(x) for x in c["r"]] == [key(x) for x in c["v"]] and len(c["r"]) >= 510 for c in S.values()) and all(len(T[a]) == 60 for a in "rv")


def say(n, good, text): held.append(bool(good and whole)); print(f"condition {n}: {'yes' if held[-1] else 'NO'}, {text}")


def found(kind, limits):
    """Is the note on the screen often enough, and more often than in r? limits: the share on a desktop and on a phone."""
    good, out = True, []
    for (home, sc), c in S.items():
        p = [(a["seen"], b["seen"]) for a, b in zip(c["r"], c["v"]) if a["kind"] == kind]
        if not p: continue
        up, down = p.count((False, True)), p.count((True, False)); chance = sum(comb(up + down, k) for k in range(up, up + down + 1)) / 2 ** (up + down); s = sum(b for _, b in p)
        good &= s >= limits[sc] * len(p) and chance <= .01; out.append(f"{home} {sc} {sum(a for a, _ in p)} -> {s} of {len(p)}")
    return good and bool(out), f"{kind}: " + "; ".join(out)


if not whole: print("the file is not whole")
a, b = found("first words", {"desktop": .65, "phone": .5}), found("whole question", {"desktop": .75, "phone": .6}); say(1, a[0] and b[0], a[1] + " | " + b[1])
far = [[x["shown"] for x in c["v"] if x["kind"] == "question elsewhere"] for c in S.values()]; far = [x for x in far if x]
c = found("one wrong word", {"desktop": .85, "phone": .75}); say(2, *c)
pairs = [(a, b) for c in S.values() for a, b in zip(c["r"], c["v"])]; had = [(a, b) for a, b in pairs if a["shown"]]
lost = [b["typed"] for a, b in had if (a["shown"], a["there"], a["seen"], 0) != (b["shown"], b["there"], b["seen"], b["nearest"])]; say(3, had and not lost, f"searches that find something in r and look different in v: {len(lost)} of {len(had)} {lost[:4]}")
new = [b for a, b in pairs if not a["shown"]]; odd = [x["typed"] for x in new if x["shown"] > 5 or bool(x["shown"]) != bool(x["nearest"])]; lone = [x["typed"] for x in new if x["kind"] in ("strangers", "small word", "common word") and x["shown"]]
say(4, new and not odd and not lone, f"where r shows nothing: more than 5 notes, or notes without the heading, or the heading without notes, in {len(odd)} of {len(new)}; of {sum(x['kind'] in ('strangers', 'small word', 'common word') for x in new)} searches whose words are nowhere, small or in many notes, {len(lone)} show something {lone[:5]}")
wrong = [x["why"] for a in "rv" for x in T[a] if x["why"].startswith("wrong")]; done = {a: sum(x["done"] for x in T[a]) for a in "rv"}
say(5, done["v"] >= 48 and not wrong, f"one wrong word, found, changed or removed, and right in the files: r {done['r']}, v {done['v']} of {len(T['v'])}; Enter opened the note at once in {sum(x['enter'] for x in T['v'])}; wrong files {len(wrong)}")
W = list(dict.fromkeys(x["typed"] for x in R if x["part"] == "time")); ms = {(sc, w): [statistics.median(x["ms"] for x in R if x["part"] == "time" and (x["arm"], x["screen"], x["typed"]) == (a, sc, w)) for a in "rv"] for sc in ("desktop", "phone") for w in W}
say(6, len(W) == 2 and all(v - r <= (5 if w == W[0] else 25) for (_, w), (r, v) in ms.items()), "one input, median ms: " + "; ".join(f"{sc}, {len(w.split())} words {r:.0f} -> {v:.0f}" for (sc, w), (r, v) in ms.items()))
say(7, len(far) == 2 and all(sum(n > 0 for n in x) <= .4 * len(x) for x in far), "questions that no note answers and that show notes all the same: " + ", ".join(f"{sum(n > 0 for n in x)} of {len(x)}" for x in far))
few = [[x["shown"] for x in c["v"] if x["kind"] == "first words elsewhere"] for c in S.values()]; print("no condition: three words about something no note covers show notes all the same in " + ", ".join(f"{sum(n > 0 for n in x)} of {len(x)}" for x in few if x))
q = found("any words", {"desktop": 0, "phone": 0})[1]; print("no condition: " + q)
print("1 TO 7 HOLD" if all(held) else "FAILED")
