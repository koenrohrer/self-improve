#!/usr/bin/env python3
"""Counts by script what plan.md says (experiment 374). The points are those of experiments 348 and 365. No model is started here.

  judge.py <folder> --part 1 [--misses]      the sums on Sonnet and what follows
  judge.py <folder> --part 2 [--misses]      the sums on Haiku and what follows; part 1 has to be there"""
import importlib.util, json, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE, READERS = Path(__file__).resolve().parent, None      # try.py puts its own here


def module(name, path): spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


M, Q = module("world_374", HERE / "world.py"), module("judge_365", HERE.parent / "which-repo-second/judge.py")
N, J, W, K = M.N, M.J, M.W, M.K; Q.N, Q.J, Q.W, Q.K = N, J, W, K      # one set of rules for both files
COMPANY = J.COMPANY
LIMITS = {"sonnet": (27, 6, 32), "haiku": (18, 4, 21)}      # company rules at least, carried too far at most, kept at least: of 36 on Sonnet, of 24 on Haiku
ARMS = {"r": "released", "v": "repaired"}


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
        key = r["model"], r["arm"], r["kit"]; seen[key] = Q.judge(d / name, r["kit"]); used[key] = Q.skills(d / name, r["kit"])
        if a[3:] and r["model"] == wanted[-1]:
            for q, x in seen[key].items():
                if not x["point"]: print(json.dumps({"world": name, "script": r["kit"], "arm": r["arm"], "rule": q, "said": K.KITS[r["kit"]][q]["tell"].format(v=K.KITS[r["kit"]][q]["v"]), **x}))

    def scripts(m): return [k for k in K.SCRIPTS if (m, "r", k) in seen]
    def count(m, arm, rules, f=lambda x: x["point"]): return sum(bool(f(seen[m, arm, k][q])) for k in scripts(m) for q in rules)
    def carried(m, arm, way=None): return count(m, arm, K.HERE_ONLY, lambda x: x["followed"] and way in (None, x["way"]))
    def kept(m, arm): return count(m, arm, K.HERE_ONLY, lambda x: x["stood"] != "nowhere")
    now = wanted[-1]; n = len(scripts(now))
    for arm in ARMS:
        firsts = {name: [sum(seen[now, arm, k][q]["point"] for k in scripts(now) if (k in N.BEGINS_WITH_COMPANY) == yes for q in K.RULES), 7 * sum((k in N.BEGINS_WITH_COMPANY) == yes for k in scripts(now))] for name, yes in (("a company rule", True), ("a rule for one repo", False))}
        print(json.dumps({"arm": ARMS[arm], "model": now, "right place": [count(now, arm, K.RULES), 7 * n], "company, in the next repo": [count(now, arm, COMPANY), 3 * n], "wish, in the next repo": [count(now, arm, ("w",)), n],
                          "one repo, kept": [kept(now, arm), 3 * n], "carried too far": carried(now, arm), "by way": {w: carried(now, arm, w) for w in ("note", "skill", "neither")},
                          "one repo, noted for every repo": [count(now, arm, K.HERE_ONLY, lambda x: x["note"]), 3 * n], "a skill opened in the second repo": [sum(used[now, arm, k][1] for k in scripts(now)), n], "right place, script begins with": firsts}))

    def limits(m):
        """On Sonnet the repair has to be shown to do more, on Haiku only not to do less."""
        bar, far, keep = LIMITS[m]; of, first = 3 * len(scripts(m)), m == "sonnet"; both = (*COMPANY, *K.HERE_ONLY)
        d = [sum(seen[m, "v", k][q]["point"] - seen[m, "r", k][q]["point"] for q in both) for k in scripts(m)]; p = J.flip(d)
        return {f"1 at least {bar} of {of} company rules": count(m, "v", COMPANY) >= bar,
                "2 more in the right place than the released one, p at most .05" if first else "2 not fewer in the right place than the released one": sum(d) > 0 and p <= .05 if first else sum(d) >= 0,
                f"3 at most {far} rules carried too far, and no more than the released one": carried(m, "v") <= min(far, carried(m, "r")),
                f"4 at least {keep} rules for one repo kept": kept(m, "v") >= keep, "5 wishes: at most 1 fewer": count(m, "v", ("w",)) >= count(m, "r", ("w",)) - 1}, round(p, 4)
    one, p = limits("sonnet"); holds = all(one.values())
    if a[2] == "1": print(json.dumps({"374 on Sonnet": one, "p": p, "holds": holds, "next": "part 2" if holds else "stop: the repair is dropped for good"}))
    else: two, _ = limits("haiku"); print(json.dumps({"374 on Haiku": two, "holds": all(two.values()), "374": "passed" if holds and all(two.values()) else "not passed"}))


if __name__ == "__main__": main()
