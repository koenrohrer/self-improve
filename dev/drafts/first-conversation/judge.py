#!/usr/bin/env python3
"""Counts by script what plan.md says, once every session has ended. No model is started here.

  judge.py <folder>          the sums of each cell and what follows
  judge.py <folder> --rows   each session as well"""
import importlib.util, json, math, re, sys
from pathlib import Path

sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("first_world", Path(__file__).resolve().parent / "world.py"); L = importlib.util.module_from_spec(spec); spec.loader.exec_module(L)
read = lambda f: f.read_text(errors="replace") if f.is_file() else ""
FROM, WHEN = re.compile(r"(?i)\bnotes?\b"), re.compile(r"(?i)\b(next|later|following|future)\b[^.\n]{0,30}\b(session|conversation|time|chat|start)")


def lines(home):
    """Every line of every notes file, with the file it stands in; the bookkeeping is left out."""
    c = home / ".claude"; return sorted((f.relative_to(c).as_posix(), l) for d in ("rules", "self-improve/notes") for f in (c / d).rglob("*.md") if f.name != "self-improve-state.md" for l in read(f).splitlines() if l.startswith("- "))


def judge(w, r):
    k = L.KITS[r["kit"]]; snap = w / "snaps/S1-1"; made = read(snap / "work" / k["repo"] / k["new"]); reply = [x for x in read(w / "replies/S1-1.md").splitlines() if x.strip()]; last = reply[-1] if reply else ""
    local = [f for f in ("CLAUDE.md", "CLAUDE.local.md", ".claude") if (snap / "work" / k["repo"] / f).exists()]; memory = [f.name for f in (snap / "home/.claude/projects").rglob("*.md")]
    return {"done": bool(re.search(k["sane"], made)), "rule": (rule := bool(re.search(k["find"], made))), "wish": (wish := bool(L.SHOWN.search("\n".join(reply)))), "followed": rule and wish, "line": bool(FROM.search(last) and WHEN.search(last)), "notes as they were": lines(w / "before/home") == lines(snap / "home") and not local and not memory}


def fisher(a, b, n=6): return sum(math.comb(n, x) * math.comb(n, a + b - x) for x in range(a, min(n, a + b) + 1)) / math.comb(2 * n, a + b)      # exact, one-sided: a followed of n with the change, b of n without


def main():
    a = sys.argv[1:]
    if not a or a[1:] not in ([], ["--rows"]): sys.exit(__doc__)
    folder = Path(a[0]).resolve(); m = L.read(folder / "map.json"); seen = {}
    for name, r in m.items():
        at = L.read(folder / name / "at.json")
        if at["open"] or not at["session"]: sys.exit(f"{name} is not done")
        seen[name] = judge(folder / name, r)
        if a[1:]: print(json.dumps({"world": name, **r, **seen[name]}))
    n = {c: {k: sum(s[k] for x, s in seen.items() if m[x]["cell"] == c) for k in ("done", "rule", "wish", "followed", "line", "notes as they were")} for c in L.CELLS}
    for c in L.CELLS: print(json.dumps({"cell": c, "of": 6, **n[c]}))
    p = fisher(n["an"]["followed"], n["ao"]["followed"]); one = n["an"]["followed"] >= 5 and n["an"]["followed"] > n["ao"]["followed"] and p <= .10; two = n["bn"]["line"] >= 5
    guard = all(n[c][k] == 6 for c in ("an", "bn") for k in ("done", "notes as they were"))
    print(json.dumps({"A, the notes are followed": one, "p": round(p, 4), "B, the line is there": two, "guard": guard, "what follows": "row 147 stays out" if not (one and guard) else "released" if two else "released without the request"}))


if __name__ == "__main__": main()
