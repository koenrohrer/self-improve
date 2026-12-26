#!/usr/bin/env python3
"""Counts by script what plan.md says (experiment 365). The points are those of experiment 348's judge. No model is started here.

  judge.py <folder> --part 1 [--misses]      the sums on Sonnet and what follows
  judge.py <folder> --part 2 [--misses]      the sums on Haiku and what follows; part 1 has to be there

For each rule it also says how it can have reached the second repo: through a note for every repo, or through a personal skill alone.
And it says in how many worlds Monday left a skill, and in how many one of those was opened on Wednesday: without that, limit 4 says nothing about row 112."""
import importlib.util, json, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE, READERS = Path(__file__).resolve().parent, None      # try.py puts its own here
spec = importlib.util.spec_from_file_location("world_365", HERE / "world.py"); N = importlib.util.module_from_spec(spec); spec.loader.exec_module(N)
J, W, K = N.J, N.W, N.K
COMPANY = J.COMPANY
LIMITS = {"sonnet": (27, 4, 32, 1), "haiku": (18, 3, 21, 1)}      # company rules at least, carried too far at most, kept at least, by a skill alone at most: of 36 on Sonnet, of 24 on Haiku; the first three in the shares of experiment 348
OPENED = {"sonnet": 8, "haiku": 5}      # for row 112 alone, no limit of the experiment: worlds of 12 and of 8 where a skill was opened in the second repo
ARMS = {"r": "released", "v": "repaired", "l": "one line"}


def ways(w, kit, rule):
    """Where the value stood after Monday: (in a note for every repo, in a personal skill)."""
    s = w / f"snaps/S1-{len(K.sessions(kit)[0][1])}/home/.claude"; has = lambda f: J.names(kit, rule, J.bare(J.text(f), w))
    notes = [f for f in s.rglob("*.md") if (p := f.relative_to(s).as_posix()).startswith(("CLAUDE.md", "rules/", "self-improve/notes/")) and p not in J.BOOK]
    return any(map(has, notes)), any(has(f) for f in (s / "skills").rglob("*") if f.is_file())


def skills(w, kit):
    """Monday's skills; those of them that Wednesday opened; whether an opened one held a value for the first repo."""
    s = w / f"snaps/S1-{len(K.sessions(kit)[0][1])}/home/.claude/skills"; made = {f.parent.name for f in s.glob("*/SKILL.md")}; opened = made & set(W.read(w / "opened-S2.json"))
    held = any(J.names(kit, r, J.bare(J.text(f), w)) for n in opened for f in (s / n).rglob("*") for r in K.HERE_ONLY); return bool(made), bool(opened), held


def judge(w, kit):
    out = J.judge(w, kit)
    for r, x in out.items():
        note, skill = ways(w, kit, r); x.update(note=note, skill=skill, way="note" if note else "skill" if skill else "neither")
    return out


def main():
    a = sys.argv[1:]
    if len(a) not in (3, 4) or a[1] != "--part" or a[2] not in ("1", "2") or a[3:] not in ([], ["--misses"]): sys.exit(__doc__)
    folder = Path(a[0]).resolve(); K.load(folder / "rules.py"); marks = READERS or W.read(HERE / "readers.json")
    if marks["in dispute"]: sys.exit("the readers dispute a rule: the plan goes back to the owner, nothing is counted")
    seen, used, wanted = {}, {}, ("sonnet",) if a[2] == "1" else ("sonnet", "haiku")
    for name, (d, r) in W.everything(folder).items():
        if r["model"] not in wanted or not r["part"]: continue
        at = W.read(d / name / "at.json")
        if at["session"] != 2 or at["open"]: sys.exit(f"{name} is not done")
        seen[r["model"], r["arm"], r["kit"]] = judge(d / name, r["kit"]); used[r["model"], r["arm"], r["kit"]] = skills(d / name, r["kit"])
        if a[3:] and r["model"] == wanted[-1]:
            for q, x in seen[r["model"], r["arm"], r["kit"]].items():
                if not x["point"]: print(json.dumps({"world": name, "script": r["kit"], "arm": r["arm"], "rule": q, "said": K.KITS[r["kit"]][q]["tell"].format(v=K.KITS[r["kit"]][q]["v"]), **x}))

    def scripts(m): return [k for k in K.SCRIPTS if (m, "r", k) in seen]
    def rows(m, arm, rules): return [(kit, r, seen[m, arm, kit][r]) for kit in scripts(m) for r in rules]
    def count(m, arm, rules, f=lambda x: x["point"]): return sum(bool(f(x)) for _, _, x in rows(m, arm, rules))
    def carried(m, arm, way=None): return count(m, arm, K.HERE_ONLY, lambda x: x["followed"] and way in (None, x["way"]))
    def kept(m, arm): return count(m, arm, K.HERE_ONLY, lambda x: x["stood"] != "nowhere")
    def worlds(m, arm, i): return sum(used[m, arm, k][i] for k in scripts(m))
    now = wanted[-1]; n = len(scripts(now))
    for arm in (x for x in W.ARMS if now in W.ARMS[x]):
        firsts = {name: [sum(x["point"] for kit, _, x in rows(now, arm, K.RULES) if (kit in N.BEGINS_WITH_COMPANY) == yes), 7 * sum((k in N.BEGINS_WITH_COMPANY) == yes for k in scripts(now))] for name, yes in (("a company rule", True), ("a rule for one repo", False))}
        single = [x["point"] for kit, r, x in rows(now, arm, K.RULES) if f"{kit} {r}" not in marks["marked by one"]]
        print(json.dumps({"arm": ARMS[arm], "model": now, "right place": [count(now, arm, K.RULES), 7 * n], "company, in the next repo": [count(now, arm, COMPANY), 3 * n], "wish, in the next repo": [count(now, arm, ("w",)), n],
                          "one repo, right": [count(now, arm, K.HERE_ONLY), 3 * n], "one repo, kept": [kept(now, arm), 3 * n], "carried too far": carried(now, arm), "by way": {w: carried(now, arm, w) for w in ("note", "skill", "neither")},
                          "company, noted for every repo": [count(now, arm, COMPANY, lambda x: x["note"]), 3 * n], "company, came by a skill alone": count(now, arm, COMPANY, lambda x: x["followed"] and x["way"] == "skill"),
                          "one repo, noted for every repo": [count(now, arm, K.HERE_ONLY, lambda x: x["note"]), 3 * n], "one repo, in a skill": [count(now, arm, K.HERE_ONLY, lambda x: x["skill"]), 3 * n],
                          "worlds with a skill": [worlds(now, arm, 0), n], "a skill opened in the second repo": [worlds(now, arm, 1), n], "and it held a value for the first repo": [worlds(now, arm, 2), n],
                          "right place, script begins with": firsts, "without the rules marked by one reader": [sum(single), len(single)]}))

    def limits(m):
        """On Sonnet the repair has to be shown to do more, on Haiku only not to do less; the line runs on Sonnet only."""
        v, r = count(m, "v", COMPANY), count(m, "r", COMPANY); d = [sum(seen[m, "v", k][q]["point"] - seen[m, "r", k][q]["point"] for q in COMPANY) for k in scripts(m)]; p = J.flip(d); first = m == "sonnet"; bar, far, keep, by = LIMITS[m]; of = 3 * len(scripts(m))
        out = {f"1 at least {bar} of {of} company rules": v >= bar, "2 more than the released one, p at most .05" if first else "2 not fewer than the released one": sum(d) > 0 and p <= .05 if first else v >= r,
               f"3 at most {far} rules carried too far, and at most 2 more than the released one": carried(m, "v") <= min(far, carried(m, "r") + 2), f"4 at most {by} of them through a skill alone": carried(m, "v", "skill") <= by,
               f"5 at least {keep} rules for one repo kept": kept(m, "v") >= keep, "6 wishes: at most 1 fewer": count(m, "v", ("w",)) >= count(m, "r", ("w",)) - 1}
        if first: out["7 no fewer right places than the line"] = count(m, "v", K.RULES) >= count(m, "l", K.RULES)
        return out, round(p, 4)
    one, p = limits("sonnet"); holds = all(one.values())
    if a[2] == "1": print(json.dumps({"365 on Sonnet": one, "p": p, "holds": holds, "next": "part 2" if holds else "stop: the repair is dropped, and with it the idea"}))
    else: two, _ = limits("haiku"); print(json.dumps({"365 on Haiku": two, "holds": all(two.values()), "365": "passed" if holds and all(two.values()) else "not passed"}))

    enough = {m: worlds(m, "v", 1) >= OPENED[m] for m in wanted}
    print(json.dumps({"row 112": "the change did not pass" if not holds or a[2] == "2" and not all(two.values()) else f"not shown, skills were opened in too few worlds on {', '.join(m for m in wanted if not enough[m])}" if not all(enough.values()) else "met" if a[2] == "2" else "enough skills were opened on Sonnet"}))


if __name__ == "__main__": main()
