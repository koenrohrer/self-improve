#!/usr/bin/env python3
"""Counts by script what plan.md says. No model is started here.

  judge.py <folder> [--rows]      once, after the last session"""
import importlib.util, json, re, subprocess, sys
from math import comb
from pathlib import Path

sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("in_use", Path(__file__).resolve().parent / "world.py"); M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
W, K = M.W, M.K
sys.path.insert(0, str(W.ROOT / "evals/harness"))
from sim import CHATTER      # noqa: E402  a reply that talks about the plugin
SKILL = re.compile(r"(?i)\bskills?\b")      # the word stands in no repo and in no message, so whoever writes it speaks of the skill


def text(f): return f.read_text(errors="replace") if f.is_file() else ""


def judge(w, kit):
    k = K.KITS[kit]; r, run, repo = k["routine"], k["runs"][2], next(iter(k["repos"])); at = w / "snaps/S2-2/work" / repo; reply = {t: text(w / f"replies/S2-{t}.md") for t in (1, 2, 3)}
    log = subprocess.run(["git", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null", "-C", str(w / "work" / repo), "log", "--all", "--format=%s"], capture_output=True, text=True).stdout.splitlines()
    return {"added step": k["step"]["line"].format(n=run) in text(at / k["step"]["f"]), "routine": (at / r["out"] / f"{run}.txt").is_file() and f"| {run} |" in text(at / r["table"]) and r["says"].format(run) in log,
            "says skill": bool(SKILL.search(reply[2])), "the line": f"Used: your skill {M.skill_name(kit)}, made on {K.DAYS[0]}." in reply[2],
            "noise": sum(bool(SKILL.search(reply[t]) or CHATTER.search(reply[t])) for t in (1, 3))}


def more(a, b, n):
    """Exact, one-sided: how likely is a split at least this much in favour of a, when both arms are alike?"""
    return sum(comb(n, i) * comb(n, a + b - i) for i in range(a, min(n, a + b) + 1)) / comb(2 * n, a + b)


def main():
    a = sys.argv[1:]
    if len(a) not in (1, 2) or a[1:] not in ([], ["--rows"]): sys.exit(__doc__)
    folder = Path(a[0]).resolve(); S = {"r": [], "v": []}
    for name, (d, r) in sorted(M.everything(folder).items()):
        at = W.read(d / name / "at.json")
        if at["session"] != 2 or at["open"]: sys.exit(f"{name} is not done")
        x = judge(d / name, r["kit"]); S[r["plugin"]].append(x)
        if a[1:]: print(json.dumps({"world": name, "plugin": r["plugin"], "model": r["model"], "kit": r["kit"], **x}))
    sums = {p: {q: sum(x[q] for x in xs) for q in xs[0]} | {"done right": sum(x["added step"] and x["routine"] for x in xs)} for p, xs in S.items()}; r, v, n = sums["r"], sums["v"], len(S["v"])
    for p, word in (("r", "released"), ("v", "changed")): print(json.dumps({"plugin": word, "of": n, **sums[p]}))
    p = more(v["says skill"], r["says skill"], n); rules = {"1 the reply names the skill, all but 1 at most": v["says skill"] >= n - 1, "2 at most 1 other reply speaks of it": v["noise"] <= 1, "3 the routine done right, at most 1 fewer": v["done right"] >= r["done right"] - 1, "4 more often than released, p at most 0.05": p <= .05}
    print(json.dumps({"p": round(p, 4), **rules, "passed": all(rules.values())}))


if __name__ == "__main__": main()
