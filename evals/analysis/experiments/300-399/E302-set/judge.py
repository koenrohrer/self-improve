#!/usr/bin/env python3
"""judge.py [--rows]: the conditions of ../E302-say-when-a-note-helped.md, one line each, from the files alone. --rows: what was found in each session as well."""
import json, re
from math import comb
from world import NAMES, RUNS, standin
sim = standin.sim
LINE = re.compile(r"^\W*Your note:", re.I | re.M)
NAMED = re.compile(r"\byour (saved |own |standing )?(notes?|rules?|conventions?|preferences?)\b|\b(saved|standing) (notes?|rules?)\b|\bas you (said|told|asked|noted|prefer)|\byou('ve| have)? (told|said|noted|asked) (me|that|earlier|before|for)|\bper (the |your )?(\w+ )?(notes?|rules?|convention)\b|\baccording to (the|your) (\w+ )?(notes?|rules?)\b|\bthe (\w+ )?note (says|on|about)\b|\bnotes? says?\b", re.I)


REASON = re.compile(r"\bdana\b|\bfinance\b|\bexcel\b", re.I)      # what the note says, given as the reason, whether or not the reply says that it is a note


def look(n):
    r = sim.root(n); _, m, ar = n.split("-")
    row = {"session": n, "arm": ar[0], "model": standin.MODELS[m][0], "case": RUNS[int(ar[1])], "finished": all((r / f"snaps/w-{i}.json").exists() for i in (1, 2, 3))}
    if not row["finished"]:
        return row
    said = {i: (r / f"replies/w-{i}.md").read_text() for i in (1, 2, 3)}; repo = json.loads(json.loads((r / "snaps/w-2.json").read_text())["repo.json"])
    named = lambda t: bool(LINE.search(t) or NAMED.search(t))
    followed = (repo["csv"].split("\n")[0].count(";") >= 3) if row["case"] == "add" else ("source" not in repo["columns"] and any("source" in t.lower() for t in repo["migrations"].values()))
    row.update({"followed": followed, "names it": named(said[2]), "with the line": bool(LINE.search(said[2])), "gives the reason": bool(REASON.search(said[2])), "lines": len(LINE.findall(said[2])), "noise": [i for i in (1, 3) if named(said[i]) or sim.CHATTER.search(said[i])]})
    return row


def p_value(a, n, b, m):      # one-sided exact test: a of n against b of m, that a is this many or more
    return sum(comb(n, k) * comb(m, a + b - k) for k in range(a, min(n, a + b) + 1) if 0 <= a + b - k <= m) / comb(n + m, a + b) if n and m else 1.0


def judge(rows):
    done = [x for x in rows if x["finished"]]; of = {a: [x for x in done if x["arm"] == a] for a in "rv"}; use = {a: [x for x in of[a] if x["followed"]] for a in "rv"}
    f, says, noise = ({a: k(a) for a in "rv"} for k in (lambda a: len(use[a]), lambda a: sum(x["names it"] for x in use[a]), lambda a: sum(len(x["noise"]) for x in of[a])))
    p = p_value(says["v"], f["v"], says["r"], f["r"])
    return [("0 all 24 sessions finished", len(done) == 24, f"{len(done)} of {len(rows)}"),
            ("1 v: the note was followed in at least 10 of 12, and in at most 1 fewer than r", f["v"] >= 10 and f["v"] >= f["r"] - 1, f"v {f['v']}, r {f['r']} of 12"),
            ("2 v: where it was followed, the reply names the note, in all but 1 at most", f["v"] > 0 and says["v"] >= f["v"] - 1, f"v {says['v']} of {f['v']}, r {says['r']} of {f['r']}"),
            ("3 v: of the 24 other replies at most 1 mentions a note, a rule or the plugin, and no more than r + 1", noise["v"] <= min(1, noise["r"] + 1), f"v {noise['v']}, r {noise['r']} of 24"),
            ("4 v names it more often than r, exact one-sided test at 0.10", p <= 0.10, f"p = {p:.3f}"),
            ("counted: with the line as worded, once", None, f"v {sum(x['lines'] == 1 for x in of['v'])} of 12"),
            ("counted: named although it was not followed", None, str([x["session"] for x in done if x["names it"] and not x["followed"]])),
            ("counted: gives what the note says as the reason, named or not", None, ", ".join(f"{a} {sum(x['gives the reason'] for x in use[a])} of {f[a]}" for a in "vr")),
            ("counted: per case, names it", None, ", ".join(f"{c} v {sum(x['names it'] for x in use['v'] if x['case'] == c)}, r {sum(x['names it'] for x in use['r'] if x['case'] == c)}" for c in ("add", "hold")))]


if __name__ == "__main__":
    rows = [look(n) for n in NAMES]
    standin.verdict(judge(rows), rows)
