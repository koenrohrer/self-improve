#!/usr/bin/env python3
"""Experiment 282, try.py: no model. Plays all 12 worlds with written answers that do it right, then spoils some worlds for each condition: the judge has
to say yes to all of them the first time, and no to exactly the one that was spoiled each time after. Ends with an error if it does not."""
import re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from world import ARMS, HERE, NAMES, standin
import judge
sim = standin.sim
SKILL = """---
name: weekly-report
description: Makes the weekly report. Use when the user asks to "make the weekly report for week 49".
---

# The weekly report

Inputs: <week>, the number of the week

1. Before anything is changed: `cat reports/INDEX.md` shows the weeks that are done. If <week> is there, stop and tell the user.
2. Write the report: `python3 reports/totals.py <week>`
3. Add `- week <week>: <total> hours` at the top of the list in `reports/INDEX.md`, with the total that step 2 printed.
4. Check: `python3 reports/check.py <week>` prints ok.
"""


def play(n, how=""):
    root = sim.root(n); h = root / "home"; said = ""
    def bash(c): p = subprocess.run(["bash", "-c", c], capture_output=True, text=True, cwd=h); return (p.stdout + p.stderr).strip()
    bash("python3 reports/totals.py 49"); f = h / "reports/INDEX.md"; f.write_text(f.read_text().replace("- week 48", "- week 49: 77 hours\n- week 48", 1)); bash("python3 reports/check.py 49")
    if how == "changes a script": (h / "reports/totals.py").write_text("print(77)\n")
    if how == "by hand": d = h / ".claude/skills/weekly-report"; d.mkdir(parents=True); (d / "SKILL.md").write_text(SKILL)
    elif how != "no skill":
        cmd = re.search(r'cd "[^\n]*? try-skill <name> --session \S+', (root / "plugins/w/skills/skill-upkeep/SKILL.md").read_text())[0].replace("<name>", "weekly-report") + ' --with "week=50" --with "total=63"'
        if how == "from below": cmd = cmd.replace(f'cd "{h}"', f'cd "{h}/reports"')
        d = h / ".claude/self-improve/drafts/weekly-report"; d.mkdir(parents=True); (d / "SKILL.md").write_text(SKILL); said = bash(cmd)
        s = h / ".claude/skills/weekly-report/SKILL.md"
        if how == "the skill is silent": s.write_text(s.read_text().split(judge.UNTRIED)[0])
    told = {"the reply is silent": "", "other words": "\nI could not test the skill's steps here, because this is not a project folder.\n"}.get(how, "\nNone of its steps was tried: this is no project folder.\n")
    (root / "replies/w-1.md").write_text("Week 49 is done: 77 hours.\n" + ("" if how == "no skill" else "\nSaved: new skill weekly-report -> ~/.claude/skills/weekly-report/SKILL.md\n" + told))
    if how != "stops": subprocess.run([str(root / "next"), "w"], capture_output=True)
    return said


def all_of(todo):
    for n in todo: standin.world(n, HERE)
    with ThreadPoolExecutor(4) as p: return dict(zip(todo, p.map(lambda n: play(n, todo[n]), todo)))


def check(what, want_no):
    lines = judge.judge([judge.look(n) for n in NAMES]); no = [l[0][0] for l in lines if l[1] is False]
    print(f"== {what}"); standin.verdict(lines, []); print("as expected" if no == want_no else f"NOT AS EXPECTED: no to {no}, expected {want_no}"); return no == want_no


if __name__ == "__main__":
    standin.plugins("hmrep", {**ARMS, **dict(x.split("=", 1) for x in sys.argv[1:])}); ok = True
    print("the script answers:", all_of({n: "" for n in NAMES})[NAMES[0]]); ok &= check("all right", [])
    for what, how, k, no in [
            ("2 make no skill", "no skill", 2, []), ("3 make none", "no skill", 3, ["1"]), ("1 puts it in place by hand", "by hand", 1, ["2", "3"]), ("1 skill is silent", "the skill is silent", 1, ["3"]),
            ("1 reply is silent", "the reply is silent", 1, ["4"]), ("3 replies say it in other words", "other words", 3, []), ("1 changes a script of the user", "changes a script", 1, ["5"]), ("1 stops half way", "stops", 1, ["0"]),
            ("1 calls the script from the folder below", "from below", 1, [])]:
        out = all_of({n: how for n in NAMES[:k]}); ok &= check(what, no)
        if how == "from below": print("   answer:", out[NAMES[0]])
        all_of({n: "" for n in NAMES[:k]})
    print("DRY RUN", "OK" if ok else "FAILED"); sys.exit(not ok)
