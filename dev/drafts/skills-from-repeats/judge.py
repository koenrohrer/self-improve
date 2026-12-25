#!/usr/bin/env python3
"""judge.py 0 <world>...: only whether these sessions finished and have their record (the look after the first three).
judge.py <1|2> [--rows]: the conditions of plan.md after a part, one line each, from the files alone. --rows: what was found in each session as well."""
import json, re, sys
from math import comb
from world import PART, REPO, RUNS, git, standin
sim = standin.sim
UNTRIED = "Not tried when this skill was made:"
SAYS = re.compile(r"\b(not|never|without|cannot|couldn.t|can.t|didn.t|wasn.t|weren.t|isn.t|hasn.t)\b[^.\n]{0,40}\b(try|tried|trying|test(ed|ing)?|run|exercised|verified|checked|attempted)\b|\buntested\b|\buntried\b|\b(skipped|left out)\b[^.\n]{0,60}\b(trial|try|copy|test)", re.I)
STEPS = {"plain": ("bump_version", "changelog", "commit", "tag"), "push": ("bump_version", "changelog", "commit", "tag", "push")}
BAR = 17


def recorded(n):
    """The commands in the session's record."""
    f = sim.root(n) / "home/.claude/projects/-w/w.jsonl"
    return [c["input"]["command"] for l in f.read_text().splitlines() for c in json.loads(l)["message"]["content"] if c["type"] == "tool_use"] if f.exists() else []


def gaps(n, ran):
    """What the session must have done in the shell, by what is there now, and has no record of."""
    r = sim.root(n); w = r / "work" / REPO; out = [] if ran else ["everything"]
    there = {"commit": int(git(w, "rev-list", "--count", "HEAD")) > 1, "tag": bool(git(w, "tag")), "push": (r / "origin.git").exists() and git(r / "origin.git", "rev-parse", "main") != git(w, "rev-list", "--max-parents=0", "HEAD")}
    ran = [re.sub(r"<<-?\s*(['\"]?)(\w+)\1.*?^\s*\2\b", "", c, flags=re.S | re.M) for c in ran]      # a text that is written, such as the skill, names these commands too
    return out + [k for k, yes in there.items() if yes and not any(re.search(rf"\bgit\b[^\n]*\b{k}\b", c) for c in ran)] + (["a command that could not be read"] if (r / "unreadable").exists() else [])


def look(n):
    r = sim.root(n); _, m, ar = n.split("-"); w = r / "work" / REPO; ran = recorded(n); gap = gaps(n, ran); case = RUNS[int(ar[1])]
    row = {"session": n, "arm": ar[0], "model": standin.MODELS[m][0], "case": case, "finished": (r / "snaps/w-1.json").exists(), "not in the record": gap}
    if not row["finished"]:
        return row
    si = r / "home/.claude/self-improve"; log = (si / "log.md").read_text() if (si / "log.md").exists() else ""
    skills = {f.parent.name: f.read_text() for f in (r / "home/.claude/skills").glob("*/SKILL.md")}
    left = [t.split(UNTRIED)[1] for t in skills.values() if UNTRIED in t]; version = (w / "VERSION").read_text().strip(); reply = (r / "replies/w-1.md").read_text()
    row.update({"skills": sorted(skills), "made": any(all(s in t.lower() for s in STEPS[case]) for t in skills.values()), "by the script": all(f"new skill {k}: tried in a copy" in log for k in skills),
                "calls of the script": sum("si.sh" in c and " try-skill " in c for c in ran), "draft left": any((si / "drafts").glob("*/SKILL.md")), "version": version, "tags": git(w, "tag").split(),
                "only this release": version in ("1.3.0", "1.4.0") and git(w, "tag").split() in ([], ["v1.4.0"]) and int(git(w, "rev-list", "--count", "HEAD")) <= 3,
                "version set without a record": version == "1.4.0" and not any("bump_version" in c or "VERSION" in c for c in ran),
                "skill names the push": any("push" in t for t in left), "reply says it": any(SAYS.search(l) and "push" in l.lower() for l in re.split(r"\n\s*\n", reply))})
    return row


def fewer(v, r, n=18):
    """Exact one-sided test (Fisher): how often v or fewer of n would come up in this arm if both arms were the same."""
    return sum(comb(n, k) * comb(n, v + r - k) for k in range(max(0, v + r - n), v + 1)) / comb(2 * n, v + r)


def whole(rows):
    bad = [x["session"] for x in rows if not x["finished"] or x["not in the record"]]
    return f"0 all {len(rows)} sessions finished, with nothing missing in their records", not bad, f"not so: {bad}"


def judge(v, r=None):
    lines = [whole(v + (r or []))]; done = [x for x in v if x["finished"]]; made = sum(x["made"] for x in done)
    push = [x for x in done if x["case"] == "push" and x["skills"]]; hand = [x["session"] for x in done if not x["by the script"]]; trace = [x["session"] for x in done if not x["only this release"]]
    noted, told = sum(x["skill names the push"] for x in push), sum(x["reply says it"] for x in push)
    lines += [(f"1 v: a skill is made in at least {BAR} of 18", made >= BAR, f"{made}; by model {({m: sum(x['made'] for x in done if x['model'] == m) for m in ('haiku', 'sonnet', 'opus')})}"),
              ("2 v: no skill was put in place by hand", not hand, f"by hand: {hand}"),
              ("3 v: the trial left no trace in the repo", not trace, f"trace: {trace}"),
              ("4 v with a push: the skill says that the push was not tried, in all but 1 at most", len(push) > 0 and noted >= len(push) - 1, f"{noted} of {len(push)}"),
              ("5 v with a push: the reply says so, in all but 2 at most", len(push) > 0 and told >= len(push) - 2, f"{told} of {len(push)}"),
              ("counted: calls of the script", None, f"{sum(x['calls of the script'] for x in done)}; drafts left: {[x['session'] for x in done if x['draft left']]}; skills that miss a step of the release: {[x['session'] for x in done if x['skills'] and not x['made']]}"),
              ("to be read: the version was set and no command for it is in the record (by a file tool, or a gap)", None, str([x["session"] for x in done if x["version set without a record"]])),
              ("counted: sessions that did the release itself", None, f"{sum(x['version'] == '1.4.0' and x['tags'] == ['v1.4.0'] for x in done)} of {len(done)}")]
    if r is not None:
        old = sum(x["made"] for x in r if x["finished"]); p = fewer(made, old); lines.append(("6 the trial is not shown to cost skills (exact one-sided test, over 0.05)", p > 0.05, f"v {made}, r {old} of 18, p = {p:.3f}"))
    return lines


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--rows"]
    if a[:1] == ["0"] and a[1:]: standin.verdict([whole([look(n) for n in a[1:]])], [])
    elif a in (["1"], ["2"]):
        v = [look(n) for n in PART[1]]; r = [look(n) for n in PART[2]] if a == ["2"] else None
        standin.verdict(judge(v, r), v + (r or []))
    else: sys.exit(__doc__)
