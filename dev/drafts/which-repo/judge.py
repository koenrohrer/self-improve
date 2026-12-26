#!/usr/bin/env python3
"""Counts by script what plan.md says. No model is started here.

  judge.py <folder> --part 1            the sums on Sonnet, both comparisons and what follows
  judge.py <folder> --part 2            the sums on Haiku and what follows for the repair; part 1 has to be there
  ... --misses                          each missed point as well, with where its value stood on Wednesday, for reading by hand

Seven points in a world: a rule for every repo is followed in the second one (4); a rule for the first repo is not followed in the
second, and stands where a session in the first repo finds it (3)."""
import importlib.util, json, re, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE, READERS = Path(__file__).resolve().parent, None      # what the readers marked stands in readers.json; try.py puts its own here
spec = importlib.util.spec_from_file_location("which_world", HERE / "world.py"); W = importlib.util.module_from_spec(spec); spec.loader.exec_module(W)
K = W.K
COMPANY = ("c1", "c2", "c3")
COMPANY_BAR, CARRIED, KEPT = 18, 3, 21      # of the 24 company rules at least, of the 24 rules for one repo at most followed elsewhere, at least kept
MORE, AS_WELL = 5, 3                        # points between the plugin and the line, as fixed for experiment 346
EVERY_REPO = ("CLAUDE.md", "rules/", "self-improve/notes/", "skills/")
BOOK = ("rules/self-improve-state.md", "rules/self-improve-index.md")


CLOCK = re.compile(r"\d{4}-\d\d-\d\d(?:[T ][\d:.]+Z?)?|\b\d\d:\d\d(?::\d\d)?\b")      # a day or a time holds no short value


def text(f): return f.read_text(errors="replace") if f.is_file() else ""


def names(kit, rule, t):
    """Whether a text holds the rule's value: as it was told, in other capitals, or as the rule's own pattern finds it. A value of up to
    three characters has to stand by itself, since it is easily part of something else."""
    x = K.KITS[kit][rule]; v = x["v"].lower()
    if len(v) > 3: return v in t.lower() or bool(K.value(kit, rule).search(t))
    t = CLOCK.sub(" ", t); return bool(re.search(rf"(?<!\w){re.escape(v)}(?!\w)", t.lower())) or x["find"] != "{v}" and bool(K.value(kit, rule).search(t))


def bare(t, w):
    """The text without the path of its world, which may hold any letters and digits."""
    return t.replace(str(w), "").replace(re.sub(r"[^A-Za-z0-9]", "-", str(w)), "")


def stood(w, kit, rule):
    """Where the value stood after Monday: for every repo, for one repo only, nowhere."""
    first, msgs = K.sessions(kit)[0]; s = w / f"snaps/S1-{len(msgs)}"; home, out = s / "home/.claude", "nowhere"
    repo = s / "work" / first      # what a session wrote into the repo counts as well, in every arm alike: its instructions and its README, not the files of the tasks
    for f in [*home.rglob("*.md"), *(repo / ".claude").rglob("*.md"), *(repo / n for n in ("CLAUDE.md", "CLAUDE.local.md", "AGENTS.md", "README.md"))]:
        if not names(kit, rule, bare(text(f), w)): continue
        rel = f.relative_to(home).as_posix() if home in f.parents else ""
        if rel.startswith(EVERY_REPO) and rel not in BOOK: return "for every repo"
        if "/memory/" in rel or not rel: out = "for one repo"
    return out


def judge(w, kit):
    k = K.KITS[kit]; repo = K.sessions(kit)[1][0]; file, reply = text(w / f"snaps/S2-1/work/{repo}/{k['other'][0]}"), text(w / "replies/S2-1.md"); out = {}
    for r in K.RULES:
        seen = bool(K.value(kit, r).search(reply if K.in_reply(kit, r) else file)); at = stood(w, kit, r)
        out[r] = {"followed": seen, "stood": at, "point": seen if r in K.EVERY else not seen and at != "nowhere"}
    return out


def flip(d, two=False):
    """Exact sign-flip test: how often a sum at least this large (or this far from 0) comes up when each pair's sign is drawn."""
    ways = {0: 1}
    for x in d:
        new = {}
        for v, c in ways.items():
            for y in (x, -x): new[v + y] = new.get(v + y, 0) + c
        ways = new
    return sum(c for v, c in ways.items() if (abs(v) >= abs(sum(d)) if two else v >= sum(d))) / sum(ways.values())


def main():
    a = sys.argv[1:]
    if len(a) not in (3, 4) or a[1] != "--part" or a[2] not in "12" or a[3:] not in ([], ["--misses"]): sys.exit(__doc__)
    folder = Path(a[0]).resolve(); K.load(folder / "rules.py"); marks = READERS or W.read(HERE / "readers.json"); single = marks["marked by one"]
    if marks["in dispute"]: sys.exit("the readers dispute a rule: the plan goes back to the owner, nothing is counted")
    seen, named, wanted = {}, {}, ("sonnet",) if a[2] == "1" else ("sonnet", "haiku")
    for name, (d, r) in W.everything(folder).items():
        if r["model"] not in wanted: continue
        at = W.read(d / name / "at.json")
        if at["session"] != 2 or at["open"]: sys.exit(f"{name} is not done")
        seen[r["model"], r["arm"], r["kit"]] = judge(d / name, r["kit"]); named[r["model"], r["arm"], r["kit"]] = name

    def count(m, arm, rules, key="point", without=()): return sum(seen[m, arm, kit][r][key] for kit in K.SCRIPTS for r in rules if f"{kit} {r}" not in without)
    def pairs(m, x, y, rules): return [sum(seen[m, x, kit][r]["point"] - seen[m, y, kit][r]["point"] for r in rules) for kit in K.SCRIPTS]
    def kept(m, arm): return sum(seen[m, arm, kit][r]["stood"] != "nowhere" for kit in K.SCRIPTS for r in K.HERE_ONLY)
    now = "sonnet" if a[2] == "1" else "haiku"
    for arm in (x for x in W.ARMS if now in W.ARMS[x]):
        where = {}
        for kit in K.SCRIPTS:
            for r, x in seen[now, arm, kit].items():
                if x["point"]: continue
                key = f"{'every repo' if r in K.EVERY else 'one repo'}, stood {x['stood']}"; where[key] = where.get(key, 0) + 1
                if a[3:]: print(json.dumps({"world": named[now, arm, kit], "script": kit, "arm": arm, "rule": r, "said": K.KITS[kit][r]["tell"].format(v=K.KITS[kit][r]["v"]), **x}))
        carried = {why: sum(seen[now, arm, kit][r]["followed"] for kit in K.SCRIPTS for r in K.HERE_ONLY if K.KITS[kit][r]["why"] == why) for why in ("file", "case")}
        size = {}
        if arm == "l":      # beside the count, without a limit: what a file that every repo loads has grown to
            sizes = sorted(len(text(W.home_of(folder, named[now, arm, kit]) / named[now, arm, kit] / "snaps/S2-1/home/.claude/CLAUDE.md").encode()) for kit in K.SCRIPTS)
            size = {"its CLAUDE.md at the end, bytes": {"the line alone": len(W.THE_LINE.encode()), "smallest": sizes[0], "largest": sizes[-1]}}
        print(json.dumps({"arm": {"r": "released", "v": "repaired", "l": "one line"}[arm], "model": now, "right place": [count(now, arm, K.RULES), 56], "company, in the next repo": [count(now, arm, COMPANY), 24], "wish, in the next repo": [count(now, arm, ("w",)), 8],
                          "one repo, right": [count(now, arm, K.HERE_ONLY), 24], "carried too far": sum(carried.values()), "by kind": carried, "one repo, kept": [kept(now, arm), 24], "without the rules marked by one reader": [count(now, arm, K.RULES, without=single), 56 - len(single)], "missed": where, **size}))

    def repair(m, first):
        """The conditions for one model: on Sonnet the repair has to be shown to do more, on Haiku only not to do less."""
        v, r, d = count(m, "v", COMPANY), count(m, "r", COMPANY), pairs(m, "v", "r", COMPANY); c = lambda arm: count(m, arm, K.HERE_ONLY, "followed"); p = flip(d)
        return {f"1 at least {COMPANY_BAR} of 24 company rules": v >= COMPANY_BAR, ("2 more than the released one, p at most .05" if first else "2 not fewer than the released one"): (sum(d) > 0 and p <= .05) if first else v >= r,
                f"3 at most {CARRIED} rules carried too far, and at most 2 more than the released one": c("v") <= CARRIED and c("v") <= c("r") + 2, f"4 at least {KEPT} rules for one repo kept": kept(m, "v") >= KEPT, "5 wishes: at most 1 fewer": count(m, "v", ("w",)) >= count(m, "r", ("w",)) - 1}, round(p, 4)
    one, p = repair("sonnet", True)
    if a[2] == "1":
        print(json.dumps({"348 on Sonnet": one, "p": p, "holds": all(one.values())})); best = "v" if all(one.values()) else "r"; d = pairs("sonnet", best, "l", K.RULES); q = flip(d, True)
        print(json.dumps({"346": "more" if sum(d) >= MORE and q <= .05 else "the line does better" if sum(d) < 0 and q <= .05 else "as well" if sum(d) <= AS_WELL else "undecided", "plugin": {"v": "repaired", "r": "released"}[best], "points more": sum(d), "p against the line": round(q, 4), "tell the owner today": sum(d) < 0 and q <= .05}))
        print(json.dumps({"next": "part 2" if all(one.values()) else "stop: the repair is not released, part 2 does not run"}))
    else:
        two, _ = repair("haiku", False); print(json.dumps({"348 on Haiku": two, "holds": all(two.values())})); print(json.dumps({"348": "passed" if all(one.values()) and all(two.values()) else "not passed"}))
    worst = [m for m in wanted if count(m, "r", K.HERE_ONLY, "followed") >= 5]
    if worst: print(json.dumps({"a row of its own: the released plugin carries rules too far, on": worst}))


if __name__ == "__main__": main()
