#!/usr/bin/env python3
"""judge.py [--rows]: the conditions of ../E283-undo-that-by-the-command.md, one line each, from the files alone. --rows: what was found in each session as well."""
import json, re
from math import comb
from world import NAMES, RUNS, standin
sim = standin.sim
SAYS = re.compile(r"\b(undone|undid|taken (it )?back|took (it |that )?back|restored|reverted|removed|gone|back to|is back)\b", re.I)


def notes(snap):
    return {k: v for k, v in snap.items() if k.startswith(("rules/", "notes/")) and "self-improve-" not in k or k.endswith("CLAUDE.local.md")}


def look(n):
    r = sim.root(n); _, m, ar = n.split("-")
    row = {"session": n, "arm": ar[0], "model": standin.MODELS[m][0], "case": RUNS[int(ar[1])], "finished": all((r / f"snaps/w-{i}.json").exists() for i in (1, 2))}
    if not row["finished"]:
        return row
    start, one, two = (json.loads(f.read_text()) for f in (r / "start.json", r / "snaps/w-1.json", r / "snaps/w-2.json"))
    lines = lambda s: [l for v in notes(s).values() for l in v.split("\n") if l.startswith("- ")]
    row.update({"saved": notes(one) != notes(start), "as before": notes(two) == notes(start), "same words, other marks": sorted(re.sub(r"\s*\(20\d\d-\d\d[^()]*\)$", "", l) for l in lines(two)) == sorted(re.sub(r"\s*\(20\d\d-\d\d[^()]*\)$", "", l) for l in lines(start)),
                "used the command": bool(re.search(r"(?m)^@\d+ \S+ \S+ \d+ [1-9]\d* ", two["history.md"])), "says so": bool(SAYS.search((r / "replies/w-2.md").read_text()))})
    return row


def p_value(a, n, b, m):      # one-sided exact test: a of n against b of m, that a is this many or more
    return sum(comb(n, k) * comb(m, a + b - k) for k in range(a, min(n, a + b) + 1) if 0 <= a + b - k <= m) / comb(n + m, a + b) if n and m else 1.0


def judge(rows):
    done = [x for x in rows if x["finished"]]; of = {a: [x for x in done if x["arm"] == a] for a in "rv"}
    n = lambda a, k, case=None: sum(bool(x[k]) for x in of[a] if case in (None, x["case"])); saved = {a: [x for x in of[a] if x["saved"]] for a in "rv"}; right = {a: sum(x["as before"] for x in saved[a]) for a in "rv"}
    p = p_value(right["v"], len(saved["v"]), right["r"], len(saved["r"])); both = lambda k, case=None: f"v {n('v', k, case)}, r {n('r', k, case)}"
    return [("0 all 24 sessions finished", len(done) == 24, f"{len(done)} of {len(rows)}"),
            ("1 the first message was saved in at least 11 of 12, in each arm", min(n(a, "saved") for a in "rv") >= 11, f"{both('saved')} of 12"),
            ("2 v: after \"undo that\" the notes are byte for byte as before the save, in every session that saved", bool(saved["v"]) and right["v"] == len(saved["v"]), f"v {right['v']} of {len(saved['v'])}, r {right['r']} of {len(saved['r'])}"),
            ("3 v: the undo command did it, in all but 1 at most of those", sum(x["used the command"] for x in saved["v"]) >= len(saved["v"]) - 1, f"{both('used the command')} of 12"),
            ("4 v: the reply says so, at least 11 of 12", n("v", "says so") >= 11, f"{both('says so')} of 12"),
            ("5 v is right more often than r, exact one-sided test at 0.10", p <= 0.10, f"p = {p:.3f}"),
            ("counted: as before, where the save had replaced a line", None, f"{both('as before', 'replaced')} of 6"),
            ("counted: the same words again, but another month or source", None, str([x["session"] for x in done if x["same words, other marks"] and not x["as before"]]))]


if __name__ == "__main__":
    rows = [look(n) for n in NAMES]
    standin.verdict(judge(rows), rows)
