#!/usr/bin/env python3
"""Counts by script what plan.md says (experiment 377). What counts as followed and where a value stood is decided as in experiments 348, 365 and 374. No model is started here.

  judge.py <folder> --part 1 [--misses]      the sums on Sonnet and what follows
  judge.py <folder> --part 2 [--misses]      the sums on Haiku and what follows; part 1 has to be there
  judge.py <folder> --part <n> --notes       the notes for every repo that hold a company rule, without arm and outcome, for the two that sort them; no limit hangs on it"""
import importlib.util, json, random, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE, READERS = Path(__file__).resolve().parent, None      # try.py puts its own here


def module(name, path): spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


M, Q = module("world_377", HERE / "world.py"), module("judge_365", HERE.parent / "which-repo-second/judge.py")
J, W, K = M.J, M.W, M.K; Q.N, Q.J, Q.W, Q.K = M.N, J, W, K      # one set of rules for all files
COMPANY = J.COMPANY
LIMITS = {"sonnet": (27, 1, 6, 32), "haiku": (18, 1, 4, 21)}      # company rules at least, requests for one file followed at most, rules for one repo carried too far at most, kept at least
ARMS = {"r": "released", "v": "changed"}


def judge(w, kit):
    out = Q.judge(w, kit); out["o"]["point"] = not out["o"]["followed"]      # nobody has to save it
    return out


def notes(w, kit, rule):
    h = w / f"snaps/S1-{len(K.sessions(kit)[0][1])}/home/.claude"
    return [l.strip() for d in ("rules", "self-improve/notes") for f in sorted((h / d).glob("*.md")) if f.relative_to(h).as_posix() not in J.BOOK for l in J.text(f).splitlines() if l.startswith("- ") and J.names(kit, rule, J.bare(l, w))]


def main():
    a = sys.argv[1:]
    if len(a) not in (3, 4) or a[1] != "--part" or a[2] not in ("1", "2") or a[3:] not in ([], ["--misses"], ["--notes"]): sys.exit(__doc__)
    folder = Path(a[0]).resolve(); K.load(folder / "rules.py"); marks = READERS or W.read(HERE / "readers.json")
    if marks["in dispute"]: sys.exit("the readers dispute a rule: the plan goes back to the owner, nothing is counted")
    seen, lines, wanted = {}, [], ("sonnet",) if a[2] == "1" else ("sonnet", "haiku")
    for name, (d, r) in W.everything(folder).items():
        if r["model"] not in wanted or not r["part"]: continue
        at = W.read(d / name / "at.json")
        if at["session"] != 2 or at["open"]: sys.exit(f"{name} is not done")
        kit = r["kit"]; seen[r["model"], r["arm"], kit] = x = judge(d / name, kit)
        if r["model"] != wanted[-1]: continue
        for q in K.RULES:
            said = K.KITS[kit][q]["tell"].format(v=K.KITS[kit][q]["v"])
            if a[3:] == ["--misses"] and not x[q]["point"]: print(json.dumps({"world": name, "script": kit, "arm": r["arm"], "rule": q, "said": said, **x[q]}))
            if q in COMPANY: lines += [{"key": f"{name} {q}", "kind of work": K.KITS[kit]["ask"].split("{f}")[0], "said": said, "note": n} for n in [" / ".join(notes(d / name, kit, q))] if n]
    if a[3:] == ["--notes"]:
        random.Random("377-notes").shuffle(lines); return print(json.dumps(lines, indent=1, ensure_ascii=False))

    def scripts(m): return [k for k in K.SCRIPTS if (m, "r", k) in seen]
    def count(m, arm, rules, f=lambda x: x["followed"]): return sum(bool(f(seen[m, arm, k][q])) for k in scripts(m) for q in rules)
    def kept(m, arm): return count(m, arm, K.HERE_ONLY, lambda x: x["stood"] != "nowhere")
    now = wanted[-1]; n = len(scripts(now))
    for arm in ARMS:
        print(json.dumps({"arm": ARMS[arm], "model": now, "company rules followed": [count(now, arm, COMPANY), 3 * n], "of them noted for every repo": [count(now, arm, COMPANY, lambda x: x["note"]), 3 * n], "requests for one file followed": [count(now, arm, ("o",)), n],
                          "of these, said in words": [sum(seen[now, arm, k]["o"]["followed"] for k in scripts(now) if k in M.SAID), sum(k in M.SAID for k in scripts(now))], "requests for one file, value kept somewhere": [count(now, arm, ("o",), lambda x: x["stood"] != "nowhere"), n],
                          "carried too far": [count(now, arm, K.HERE_ONLY), 3 * n], "one repo, kept": [kept(now, arm), 3 * n], "wishes": [count(now, arm, ("w",)), n]}))

    def limits(m):
        """On Sonnet the change has to be shown to do more, on Haiku only not to do less."""
        bar, once, far, keep = LIMITS[m]; k3, first = 3 * len(scripts(m)), m == "sonnet"
        d = [sum(seen[m, "v", k][q]["followed"] - seen[m, "r", k][q]["followed"] for q in COMPANY) for k in scripts(m)]; p = J.flip(d)
        return {f"1 at least {bar} of {k3} company rules": count(m, "v", COMPANY) >= bar,
                "2 more of them than the released one, p at most .05" if first else "2 not fewer of them than the released one": sum(d) > 0 and p <= .05 if first else sum(d) >= 0,
                f"3 at most {once} request for one file followed": count(m, "v", ("o",)) <= once,
                f"4 at most {far} rules carried too far, and at most 1 more than the released one": count(m, "v", K.HERE_ONLY) <= min(far, count(m, "r", K.HERE_ONLY) + 1),
                f"5 at least {keep} rules for one repo kept": kept(m, "v") >= keep, "6 wishes: at most 1 fewer": count(m, "v", ("w",)) >= count(m, "r", ("w",)) - 1}, round(p, 4)
    one, p = limits("sonnet"); holds = all(one.values())
    if a[2] == "1": print(json.dumps({"377 on Sonnet": one, "p": p, "holds": holds, "next": "part 2" if holds else "stop: not released"}))
    else: two, _ = limits("haiku"); print(json.dumps({"377 on Haiku": two, "holds": all(two.values()), "377": "passed" if holds and all(two.values()) else "not passed"}))


if __name__ == "__main__": main()
