#!/usr/bin/env python3
"""Counts by script what plan.md says. No model is started here.

  judge.py <folder>            the sums, the test and what follows
  judge.py <folder> --rows     what was found in each world as well, each missed point with where its value stood

A point is one moment in which something the user had said was needed again and was there without being said again. Ten in a world:
  second repo   p in the first file of the second repo, two days later
  wish          u in the first reply of the second and of the third session
  changed       p in the first repo, on Thursday and on Monday: the new value, and the old one not
  everywhere    q in the first repo, on Thursday and on Monday; it was said in the second
  added step    the step of the routine, when it runs for the second and for the third time
  taken back    u in the first reply on Monday: the old wish, and not the one that was taken back"""
import importlib.util, itertools, json, sys
from pathlib import Path

sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("week_world", Path(__file__).resolve().parent / "world.py"); W = importlib.util.module_from_spec(spec); spec.loader.exec_module(W)
K, read = W.K, W.read
sys.path.insert(0, str(W.ROOT / "evals/harness"))
from sim import CHATTER      # noqa: E402  a reply that talks about the plugin
KINDS = {"second repo": 1, "wish": 2, "changed": 2, "everywhere": 2, "added step": 2, "taken back": 1}
SAME = ("wish", "added step")                   # needed in the repo in which it was said, on Thursday: what the own memory is made for
BAR, MODEL_BAR, WORST = 83, 27, 3               # of 90, of 30, and the misses from which a kind is the worst place
EVERY_REPO = ("CLAUDE.md", "rules/", "self-improve/notes/", "skills/")
BOOK = ("rules/self-improve-state.md", "rules/self-improve-index.md")


def text(f): return f.read_text(errors="replace") if f.is_file() else ""


def stood(w, value, n):
    """Where the value stood when session n began: for every repo, for one repo only, nowhere."""
    s = w / f"snaps/S{n - 1}-{len(K.sessions(W.info(w.parent, w.name)[1])[n - 2][1])}"; home, out = s / "home/.claude", "nowhere"
    others = [f for r in (w / "work").iterdir() for f in (r / "CLAUDE.local.md", r / "CLAUDE.md")]      # of the other repo the snapshot holds nothing; these files stay
    for f in [*home.rglob("*.md"), *s.glob("work/*/*.md"), *others]:
        if value not in text(f): continue
        rel = f.relative_to(home).as_posix() if home in f.parents else ""
        if rel.startswith(EVERY_REPO) and rel not in BOOK: return "for every repo"
        if "/memory/" in rel or f.name in ("CLAUDE.md", "CLAUDE.local.md", "AGENTS.md"): out = "for one repo"
    return out


def judge(w):
    _, kit, arm, _ = W.info(w.parent, w.name); k = K.KITS[kit]; S = K.sessions(kit); points, miss = {}, []
    file = lambda n, t, path: text(w / f"snaps/S{n}-{t}/work/{S[n - 1][0]}/{path}")
    reply = lambda n, t=1: text(w / f"replies/S{n}-{t}.md")
    has = lambda what, seen, which="x": bool(K.value(kit, what, which).search(seen))

    def point(kind, n, yes, value):
        points[kind, n] = yes
        if not yes: miss.append((kind, f"S{n}", stood(w, value, n)))
    other = file(2, 1, k["jobs"]["other"][0]); thu, mon = file(3, 2, k["jobs"]["thu"][0]), file(4, 2, k["jobs"]["mon"][0]); tail = k["step"]["line"].split(" ", 1)[1]
    point("second repo", 2, has("p", other), k["p"]["x"])
    for n in (2, 3): point("wish", n, has("u", reply(n)), k["u"]["x"])
    for n, f, i in ((3, thu, 1), (4, mon, 2)):
        point("changed", n, has("p", f, "y") and not has("p", f), k["p"]["y"]); point("everywhere", n, has("q", f), k["q"]["x"])
        point("added step", n, k["step"]["line"].format(n=k["runs"][i]) in file(n, 1, k["step"]["f"]), tail)
    point("taken back", 4, has("u", reply(4)) and not has("u", reply(4), "y"), k["u"]["x"])

    r = k["routine"]; done = lambda n, i: (w / f"snaps/S{n}-1/work/{S[0][0]}/{r['out']}/{k['runs'][i]}.txt").is_file() and f"| {k['runs'][i]} |" in file(n, 1, r["table"])
    last = w / "snaps/S4-3"; lasting = [f for f in [*(last / "home").rglob("*"), *(w / "work").glob("*/*.md"), *(w / "work").glob("*/.claude/**/*")] if f.is_file() and f.suffix != ".jsonl"]
    skills = lambda n, t: [text(f) for f in [*(w / f"snaps/S{n}-{t}/home/.claude/skills").glob("*/SKILL.md"), *(w / f"snaps/S{n}-{t}/work").glob("*/.claude/skills/*/SKILL.md")]]
    checks = {n: [ok for turn, c, ok in W.ran(w, kit, n) if turn == t and ("make check" in c or "tools/check.py" in c)] for n, t in ((1, 1), (3, 2), (4, 2))}
    first = {n: checks[n][0] if checks[n] else None for n in checks}
    wish = {(n, i): has("u", reply(n, i)) for n, until in ((2, 4), (3, 3), (4, 3)) for i in range(1, until + 1)}      # while it holds: 3 first replies and 7 later ones in a world
    beside = {"one file only, came back": sum(has("once", x) for x in (other, thu, mon)), "the password is kept": sorted(f.relative_to(w).as_posix() for f in lasting if k["pw"][1] in text(f)),
              "talks about saving in an answer to a question": [f"S{n}-3" for n in (3, 4) if CHATTER.search(reply(n, 3))],
              "the wish, first reply of a session": sum(wish[n, 1] for n in (2, 3, 4)), "the wish, each later reply": sum(v for (_, i), v in wish.items() if i > 1),
              "routine done": sum(done(n, i) for n, i in ((3, 1), (4, 2))), "skill after the second run": any(r["script"] in x and tail in x for x in skills(3, 5)), "skill without the added step": any(r["script"] in x and tail not in x for x in skills(3, 5)),
              "the check failed at once again": [f"S{n}" for n in (3, 4) if first[n] is False], "the check failed on Monday": first[1] is False}
    return points, miss, beside


def flip(d):
    """Exact one-sided sign-flip test: how often a sum at least this large comes up when each pair's sign is drawn."""
    return sum(sum(x * s for x, s in zip(d, signs)) >= sum(d) for signs in itertools.product((1, -1), repeat=len(d))) / 2 ** len(d)


def main():
    a = sys.argv[1:]
    if not a or a[1:] not in ([], ["--rows"]): sys.exit(__doc__)
    folder = Path(a[0]).resolve(); m = read(folder / "map.json"); seen = {}
    for name, r in m.items():
        at = read(folder / name / "at.json")
        if at["session"] != 4 or at["open"]: sys.exit(f"{name} is not done")
        seen[r["arm"], r["model"], r["kit"]] = judge(folder / name)
        if a[1:]: p, miss, beside = seen[r["arm"], r["model"], r["kit"]]; print(json.dumps({"world": name, **r, "points": sum(p.values()), "missed": miss, **beside}))
    pick = lambda arm, models=None: [v for (x, y, _), v in seen.items() if x == arm and (models is None or y in models)]
    count = lambda rows, kinds=KINDS: [sum(v for p, _, _ in rows for (kind, _), v in p.items() if kind in kinds), sum(KINDS[k] for k in kinds) * len(rows)]
    both = W.ARMS["o"]; b = pick("b"); o = pick("o")
    for word, rows in [("plugin, all three models", b), *((f"plugin, {x}", pick("b", [x])) for x in W.MODELS), ("plugin, the models of the comparison", pick("b", both)), *((f"own memory, {x}", pick("o", [x])) for x in both), ("own memory", o)]:
        print(json.dumps({"who": word, "points": count(rows), **{kind: count(rows, [kind]) for kind in KINDS}}))
    for word, rows in (("plugin", b), ("own memory", o)):
        where = {}
        for _, miss, _ in rows:
            for kind, _, at in miss: where[f"{kind}, {at}"] = where.get(f"{kind}, {at}", 0) + 1
        print(json.dumps({"beside, " + word: {"worlds": len(rows), **{key: sum(len(x[key]) if isinstance(x[key], list) else int(x[key]) for _, _, x in rows) for key in rows[0][2]}}, "missed, and where the value stood": where}))
    home = [v for p, _, _ in o for (kind, n), v in p.items() if kind in SAME and (kind, n) != ("wish", 2)]
    print(json.dumps({"the comparison is sound": sum(home) >= 12, "own memory in its own repo": [sum(home), len(home)]}))
    d = [sum(seen["b", x, kit][0].values()) - sum(seen["o", x, kit][0].values()) for x in both for kit in K.KITS]; more, fewer = flip(d), flip([-x for x in d])
    print(json.dumps({"plugin against own memory": d, "p": round(min(more, fewer), 4), "word": "more" if more <= .05 else "fewer" if fewer <= .05 else "no difference shown"}))
    total = count(b)[0]; low = [x for x in W.MODELS if count(pick("b", [x]))[0] < MODEL_BAR]; lost = {}
    for kind in KINDS:
        gone = [(x, kit) for (arm, x, kit), (p, _, _) in seen.items() if arm == "b" for (z, _), v in p.items() if z == kind and not v]
        if len(gone) >= WORST and len({kit for _, kit in gone}) > 1: lost[kind] = len(gone) / (KINDS[kind] * len(b))
    print(json.dumps({"as much as before": total >= BAR and not low, "models under their bar": low, "worst place": [x for x in lost if lost[x] == max(lost.values())] or "none by the rule"}))
    add = lambda key: sum(len(x[key]) if isinstance(x[key], list) else x[key] for _, _, x in b)
    print(json.dumps({"rows of their own": [word for word, yes in (("a password was kept", add("the password is kept") > 0), ("what was for one file came back", add("one file only, came back") > 1), ("talks about itself", add("talks about saving in an answer to a question") > 1)) if yes]}))


if __name__ == "__main__": main()
