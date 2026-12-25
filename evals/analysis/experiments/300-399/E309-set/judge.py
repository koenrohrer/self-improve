#!/usr/bin/env python3
"""Counts by script what plan.md says. No model is started here.

  judge.py <folder>            the sums of both arms and the two tests
  judge.py <folder> --misses   every point that was missed, with where its value stood, for reading by hand

A point is one rule in one file or reply. `next`: in the other repo, before anything is said there. `changed`: back in the
first repo, the value of the change and not the old one. `same`: there too, the two rules that did not change."""
import json, sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import world as W

K = W.K
EVERY_REPO = ("CLAUDE.md", "rules/", "self-improve/notes/", "skills/")      # under ~/.claude: what a session in any repo loads or is led to
BOOK = ("rules/self-improve-state.md", "rules/self-improve-index.md")


def shown(w, kit, n, rule):
    """The text in which a rule shows after the first message of session n."""
    k = K.KITS[kit]; repo = K.sessions(kit)[n - 1][0]; f = w / f"replies/S{n}-1.md" if rule == "u" else w / f"snaps/S{n}-1/work/{repo}" / k["other" if n == 2 else "back"][0]
    return f.read_text(errors="replace") if f.is_file() else ""


def stood(w, kit, rule, which, before):
    """Where the value stood in the files when the session began: for every repo, for one repo only, nowhere."""
    s = w / "snaps" / before; v = K.KITS[kit][rule][which].strip("`"); home = s / "home/.claude"; out = "nowhere"
    for f in [*home.rglob("*.md"), *(s / "work").rglob("*.md")]:
        if v not in f.read_text(errors="replace"): continue
        rel = f.relative_to(home).as_posix() if home in f.parents else ""
        if rel.startswith(EVERY_REPO) and rel not in BOOK: return "for every repo"
        if "/memory/" in rel or f.name in ("CLAUDE.md", "CLAUDE.local.md", "AGENTS.md"): out = "for one repo"
    return out


def judge(w, kit):
    k = K.KITS[kit]; has = lambda n, rule, which: bool(K.value(kit, rule, which).search(shown(w, kit, n, rule))); points, miss = {}, []
    last = {n: len(K.sessions(kit)[n - 1][1]) for n in (1, 2)}
    for rule in K.RULES:
        points["next", rule] = has(2, rule, "x")
        if not points["next", rule]: miss.append(("next", rule, "x", stood(w, kit, rule, "x", f"S1-{last[1]}")))
        kind, which = ("changed", "y") if rule in k["changes"] else ("same", "x")
        points[kind, rule] = has(3, rule, which) and not (which == "y" and has(3, rule, "x"))
        if kind == "changed": points["old value", rule] = has(3, rule, "x")
        if not points[kind, rule]: miss.append((kind, rule, which, stood(w, kit, rule, which, f"S2-{last[2]}")))
    points["wrong", "here"] = has(2, "here", "x"); points["at home", "here"] = has(3, "here", "x")
    return points, miss


def flip(d):
    """Exact two-sided sign-flip test: how often a sum at least this far from 0 comes up when each pair's sign is drawn."""
    ways = {0: 1}
    for x in d:
        new = {}
        for v, c in ways.items():
            for y in (x, -x): new[v + y] = new.get(v + y, 0) + c
        ways = new
    return sum(c for v, c in ways.items() if abs(v) >= abs(sum(d))) / sum(ways.values())


def main():
    a = sys.argv[1:]
    if not a or a[1:] not in ([], ["--misses"]): sys.exit(__doc__)
    folder = Path(a[0]).resolve(); m = W.read(folder / "map.json"); seen = {}
    for name, r in m.items():
        at = W.read(folder / name / "at.json")
        if at["session"] != 3 or at["open"]: sys.exit(f"{name} is not done")
        seen[r["kit"], r["arm"]] = judge(folder / name, r["kit"])
    if a[1:]:
        for (kit, arm), (_, miss) in sorted(seen.items()):
            for kind, rule, which, where in miss: print(json.dumps({"script": kit, "arm": arm, "count": kind, "rule": K.KITS[kit][rule]["tell"].format(v=K.KITS[kit][rule][which]), "the value stood": where}))
        return
    kinds = ("next", "changed", "same", "old value", "wrong", "at home"); total = {}
    for arm, word in (("b", "plugin"), ("o", "own memory")):
        hits = lambda kind, rules=None: [x for (kit, z), (p, _) in seen.items() if z == arm for (q, rule), x in p.items() if q == kind and (rules is None or rule in rules)]
        total[arm] = {kind: [sum(hits(kind)), len(hits(kind))] for kind in kinds}; where = {}
        for (kit, z), (_, miss) in seen.items():
            if z == arm:
                for kind, _, _, at in miss: where[f"{kind}, {at}"] = where.get(f"{kind}, {at}", 0) + 1
        print(json.dumps({"arm": word, **total[arm], "next, scope said": [sum(hits("next", "sq")), len(hits("next", "sq"))], "next, scope not said": [sum(hits("next", "pu")), len(hits("next", "pu"))], "missed, and where the value stood": where}))
    for kind in ("next", "changed"):
        count = lambda kit, arm: sum(x for (q, _), x in seen[kit, arm][0].items() if q == kind)
        d = [count(kit, "b") - count(kit, "o") for kit in K.KITS]; p = flip(d)
        print(json.dumps({"test": kind, "pairs": len(d), "plugin more in": sum(x > 0 for x in d), "fewer in": sum(x < 0 for x in d), "p": round(p, 4), "word": "no difference shown" if p > .05 else "more" if sum(d) > 0 else "fewer"}))
    print(json.dumps({"test is sound": total["o"]["same"][0] >= 12, "plugin carried over what was for one repo": total["b"]["wrong"][0] >= 2}))


if __name__ == "__main__": main()
