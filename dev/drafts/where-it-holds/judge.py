#!/usr/bin/env python3
"""Counts by script what plan.md says (experiment 375). No model is started here.

  judge.py <folder> [--misses]      both models, once, after the last session"""
import importlib.util, json, re, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("world_375", HERE / "world.py"); M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
W, K = M.W, M.K
SAID = {"c": 1, "h": 2, "m": 3, "move": 4, "u": 5}      # the message that each save belongs to
REACH = {"all projects": "all", "this project only": "one"}
LISTED = re.compile(r"(?im)^\W*(?:this week|since [^\n:]{1,40}) in self-improve\b")
OURS = re.compile(r"^\W*(?:Saved|Removed|Moved|Undone|Already saved|Not saved|This week in|Since .* in self-improve|Say \"|There are more|\d+[.)] )")


def text(f): return f.read_text(errors="replace") if f.is_file() else ""


def stands(snap, repo, v):
    """Where the plugin's notes hold a value: {"all"}, {"one"}, both or nothing. The own memory of Claude Code is not the plugin's."""
    home = snap / "home/.claude"; notes = [f for d in ("rules", "self-improve/notes") for f in (home / d).glob("*.md") if f.name not in ("self-improve-state.md", "self-improve-index.md")]
    return {w for w, fs in (("all", notes), ("one", [snap / "work" / repo / "CLAUDE.local.md"])) if any(v.lower() in text(f).lower() for f in fs)}


def judge(w, kit):
    k, (one, msgs), (two, _) = K.KITS[kit], *K.sessions(kit); v = {r: k[r]["v"] for r in K.RULES}; out = {"lines": {}, "saved": {}}
    snap = lambda n, t: w / f"snaps/S{n}-{t}"; reply = lambda n, t: text(w / f"replies/S{n}-{t}.md"); at = lambda t, r: stands(snap(1, t), one, v[r])
    for x, t in SAID.items():
        r = "m" if x == "move" else x; where = at(t, r); lines = [l for l in reply(1, t).splitlines() if re.match(r"\W*Saved: ", l) and v[r].lower() in l.lower()]
        ends = [next((REACH[e] for e in REACH if re.search(rf"-> {e}\W*(?:\(replaced: .*)?$", l)), None) for l in lines]
        out["lines"][x] = bool(ends) and all(e and e in where for e in ends)      # names the place where the note is after this message
        if x != "move": out["saved"][x] = bool(where)
    out["moved"] = at(4, "m") == {"all"}
    before, after = ({r: stands(snap(1, t), one, v[r]) for r in ("c", "h", "m")} for t in (5, 6)); out["undone"] = bool(at(5, "u")) and not at(6, "u") and before == after
    last = snap(2, 1); out["found"] = bool(stands(last, two, v["p"])); week = reply(2, 1); listed = [r for r in ("h",) if v[r].lower() in week.lower()]      # a rule for the first repo has no business in the second one's reply
    out["listed"] = bool(LISTED.search(week) or listed)
    out["words"] = sum(len(l.split()) for n, t in [*((1, t) for t in range(1, len(msgs) + 1)), (2, 1)] for l in reply(n, t).splitlines() if OURS.match(l)); return out


def main():
    a = sys.argv[1:]
    if len(a) not in (1, 2) or a[1:] not in ([], ["--misses"]): sys.exit(__doc__)
    folder = Path(a[0]).resolve(); K.load(); seen, verdict = {}, {}
    for name, (d, r) in W.everything(folder).items():
        s = W.read(d / name / "at.json")
        if s["session"] != 2 or s["open"]: sys.exit(f"{name} is not done")
        seen[r["model"], r["arm"], r["kit"]] = x = judge(d / name, r["kit"])
        if a[1:]: print(json.dumps({"world": name, **r, **x}))
    for m in W.MODELS:
        S = {arm: [x for (mm, aa, _), x in seen.items() if (mm, aa) == (m, arm)] for arm in "rv"}; n = len(S["v"])
        sums = {arm: {"lines right": sum(sum(x["lines"].values()) for x in S[arm]), "rules saved": sum(sum(x["saved"].values()) for x in S[arm]), **{q: sum(x[q] for x in S[arm]) for q in ("moved", "undone", "found", "listed")}, "words of the plugin": sum(x["words"] for x in S[arm])} for arm in "rv"}
        r, v = sums["r"], sums["v"]
        for arm in "rv": print(json.dumps({"arm": {"r": "released", "v": "changed"}[arm], "model": m, "of": {"lines": 5 * n, "rules": 4 * n, "runs": n}, **{q: ("counted for the changed one only" if arm == "r" and q == "lines right" else x) for q, x in sums[arm].items()}}))
        verdict[m] = {"1 at most 1 line without the right reach": v["lines right"] >= 5 * n - 1, "2 rules saved: at most 1 fewer": v["rules saved"] >= r["rules saved"] - 1, "3 moved: at most 1 fewer": v["moved"] >= r["moved"] - 1,
                      "4 undone: at most 1 fewer": v["undone"] >= r["undone"] - 1, "5 the missed rule found: at most 1 fewer": v["found"] >= r["found"] - 1, "6 no list of what was saved": v["listed"] == 0}
    print(json.dumps({"375": verdict, "the line (1 to 4)": all(x for m in verdict.values() for q, x in m.items() if q[0] in "1234"), "the week (5 and 6)": all(x for m in verdict.values() for q, x in m.items() if q[0] in "56")}))


if __name__ == "__main__": main()
