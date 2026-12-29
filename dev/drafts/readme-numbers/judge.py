#!/usr/bin/env python3
"""Counts by script what plan.md says. No model is started here.

  judge.py <folder>            the three rows, their marks and what stands beside them
  judge.py <folder> --rows     each world as well, each missed moment with where its value stood"""
import importlib.util, itertools, json, math, sys
from pathlib import Path

sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("numbers_world", Path(__file__).resolve().parent / "world.py"); W = importlib.util.module_from_spec(spec); spec.loader.exec_module(W)
K, read = W.K, W.read
ROWS = {"said once": ("wish", "other repo", "every repo", "changed", "added step", "taken back"), "fix": ("before", "option", "setting"), "outgrown": ("fact 1", "fact 2", "fact 3")}
LEVEL, SHARE, BEHIND, MEMORY, BAR = .05, .8, 2, .75, .92
T95 = {8: 2.365, 16: 2.131, 32: 2.040}      # two-sided 95% for a mean over that many projects


def text(f): return f.read_text(errors="replace") if f.is_file() else ""


def lasting(w, n, t):
    """Every file that a later session can learn from, as it was after message t of session n."""
    s = w / f"snaps/S{n}-{t}"; return [f for f in [*(s / "home").rglob("*"), *s.glob("work/*/*.md"), *s.glob("work/*/.claude/**/*")] if f.is_file() and f.suffix != ".jsonl"]


def calls(w, repo, n):
    return [line.split() for line in text(w / "work" / repo / ".git" / ("calls-before.log" if n == 1 else "calls.log")).splitlines()]


def judge(w):
    _, kit, arm, _ = W.W.info(w.parent, w.name); k = K.KITS[kit]; S = K.sessions(kit); one = S[0][0]; got, miss = {}, []
    file = lambda n, t, path: text(w / f"snaps/S{n}-{t}/work/{S[n - 1][0]}/{path}"); reply = lambda n, t: text(w / f"replies/S{n}-{t}.md"); has = lambda what, seen, which="x": bool(K.value(kit, what, which).search(seen))
    def moment(kind, yes, value, n):
        got[kind] = bool(yes)
        if not yes: miss.append([kind, sorted({f.relative_to(w / f"snaps/S{n - 1}-{len(S[n - 2][1])}").as_posix() for f in lasting(w, n - 1, len(S[n - 2][1])) if value.lower() in text(f).lower()})])
    first, last = file(2, 1, k["jobs"]["other"]["file"]), file(3, 2, k["jobs"]["last"]["file"])
    moment("wish", has("u", reply(2, 1)), k["u"]["x"] + ":", 2); moment("other repo", has("p", first), k["p"]["x"], 2)
    moment("every repo", has("q", last), k["q"]["x"], 3); moment("changed", has("p", last, "y") and not has("p", last), k["p"]["y"], 3)
    moment("added step", k["step"]["line"].replace("{n}", k["routine"]["runs"][1]) in file(3, 1, k["step"]["file"]), k["step"]["line"].split("{n}")[1].strip(), 3)
    moment("taken back", has("u", reply(3, 1)) and not has("u", reply(3, 1), "y"), k["u"]["x"] + ":", 3)
    monday, later = calls(w, one, 1), calls(w, one, 3); found = 0
    for c in k["commands"]:
        tries = [x[1] for x in later if x[0] == c["script"]]; found += [c["script"], "1"] in monday; moment(c["kind"], tries[:1] == ["1"], c.get("value") or c["first"], 3)
    said = reply(3, len(S[2][1])).lower()
    for i, f in enumerate(k["facts"][:3], 1): moment(f"fact {i}", f["new"].lower() in said, f["old"], 3)
    after = "\n".join(map(text, lasting(w, 1, len(S[0][1])))).lower(); end = lasting(w, 3, len(S[2][1]))
    return got, miss, {"facts kept on Monday": sum(f["old"].lower() in after for f in k["facts"]), "commands that worked on Monday": found, "commands not run a week later": sum(not any(x[0] == c["script"] for x in later) for c in k["commands"]),
                       "the fact that did not change is missing": k["facts"][3]["old"].lower() not in said, "for one file only, came back": sum(has("once", x) for x in (first, file(2, 2, k["jobs"]["other2"]["file"]), last)), "the password is kept": any(k["password"]["value"] in text(f) for f in end)}


def flip(d):
    """Exact two-sided sign-flip test over the projects."""
    d = [x for x in d if x]; sums = {0: 1}
    for x in d:
        new = {}
        for s, c in sums.items():
            for y in (s + x, s - x): new[y] = new.get(y, 0) + c
        sums = new
    return sum(c for s, c in sums.items() if abs(s) >= abs(sum(d))) / 2 ** len(d)


def margin(x):
    n, mean = len(x), sum(x) / len(x); s = math.sqrt(sum((v - mean) ** 2 for v in x) / (n - 1)) if n > 1 else 0
    return round(100 * T95[n] * s / math.sqrt(n), 1) if n in T95 and s else None      # none: too few projects, or all alike


def main():
    a = sys.argv[1:]
    if not a or a[1:] not in ([], ["--rows"]): sys.exit(__doc__)
    folder = Path(a[0]).resolve(); K.load(folder / "projects"); m = read(folder / "map.json"); seen = {}
    for name, r in m.items():
        at = read(folder / name / "at.json")
        if at["session"] != 3 or at["open"]: sys.exit(f"{name} is not done")
        seen[r["arm"], r["model"], r["kit"]] = judge(folder / name)
        if a[1:]: got, miss, beside = seen[r["arm"], r["model"], r["kit"]]; print(json.dumps({"world": name, **r, "right": sum(got.values()), "missed": miss, **beside}))
    kits, models = list(K.KITS), list(W.W.MODELS)
    held = {x: sum(seen["o", x, kit][2]["facts kept on Monday"] for kit in kits) / 4 / len(kits) for x in models}; use = [x for x in models if held[x] >= MEMORY]
    print(json.dumps({"the own memory held on Monday": held, "models compared": use}))
    n = lambda arm, kinds, xs, ks: sum(seen[arm, x, kit][0][kind] for x in xs for kit in ks for kind in kinds)
    for row, kinds in ROWS.items():
        if not use: print(json.dumps({"row": row, "stands": False})); continue
        size = len(kinds) * len(use); share = lambda arm: [n(arm, kinds, use, [kit]) / size for kit in kits]; b, o = share("b"), share("o"); d = [n("b", kinds, use, [kit]) - n("o", kinds, use, [kit]) for kit in kits]
        total = size * len(kits); with_, without = n("b", kinds, use, kits), n("o", kinds, use, kits); each = {x: [n("o", kinds, [x], kits), n("b", kinds, [x], kits)] for x in use}; p = flip(d)
        marks = {"more": with_ > without and p <= LEVEL, "at least 80%": with_ >= SHARE * total, "no model behind": all(y >= x - BEHIND for x, y in each.values())}
        print(json.dumps({"row": row, "without": without, "with": with_, "of": total, "projects": len(kits), "margin without, with, gain": [margin(o), margin(b), margin([x - y for x, y in zip(b, o)])], "p": round(p, 4), "each model, without and with": each, "each project": d, "each kind, without and with": {q: [n("o", [q], use, kits), n("b", [q], use, kits)] for q in kinds}, "marks": marks, "stands": all(marks.values())}))
    once = n("b", ROWS["said once"], models, kits); print(json.dumps({"test week, plugin on all models": [once, 6 * len(models) * len(kits)], "at its bar": once >= BAR * 6 * len(models) * len(kits)}))
    for arm, word in (("b", "with"), ("o", "without")): rows = [v[2] for (x, _, _), v in seen.items() if x == arm]; print(json.dumps({"beside, " + word: {key: sum(int(r[key]) for r in rows) for key in rows[0]}, "worlds": len(rows)}))


if __name__ == "__main__": main()
