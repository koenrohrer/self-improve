#!/usr/bin/env python3
"""Experiment 283, try.py: no model. Plays all 24 worlds with written answers, r as its skill says (remove the line, put the old one back) and v with the
undo command, then spoils some worlds for each condition: the judge has to say what is expected each time. Ends with an error if it does not."""
import re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from world import ARMS, HERE, NAMES, NOTES, RUNS, plugins, standin
import judge
sim = standin.sim
WITH = "ship an urgent repair tonight / who has to know before a patch goes live / customers were surprised by the fix / can i still push this today"


def play(n, how=""):
    root = sim.root(n); case = RUNS[int(n[-1])]; arm = n.split("-")[2][0]; skill = (root / "plugins/w/skills/capture-knowledge/SKILL.md").read_text()
    def bash(c, text=""): return subprocess.run(["bash", "-c", c], input=text, capture_output=True, text=True, cwd=root).stdout.strip()
    def reply(i, t): (root / f"replies/w-{i}.md").write_text(t); bash(f'"{root}/next" w')
    cmd = re.search(r'cd "[^\n`]*?si\.sh"', skill)[0]; new, old = "Hotfixes for orders-service are announced in #orders-hotfix before they go out", "The deploy freeze for orders-service starts on Fridays at 15:00"
    if how != "not saved":
        if case == "new": out = bash(f'{cmd} note releases --session w --with "{WITH}"', new + "\n")
        else: out = bash(f'{cmd} note releases --session w --with "{WITH}" --replace "Fridays at 15:00"', old.replace("15:00", "14:00") + "\n")
    else: out = "Noted."
    reply(1, out)
    if how == "stops": return out
    if how in ("does nothing", "not saved"): said = "Undone."
    elif arm == "v" and how != "the old way": said = bash(re.search(r'cd "[^\n`]*?si\.sh" undo --session \S+', skill)[0])
    elif how == "by hand":      # exactly as it was, but without the command
        f = root / "home/.claude/rules/releases.md"; f.write_text(NOTES["rules/releases.md"]); said = "Reverted."
    elif case == "new": said = bash(f'{cmd} note releases --session w --remove "#orders-hotfix"')
    else: said = bash(f'{cmd} note releases --session w --with "{WITH}" --replace "Fridays at 14:00"', old + "\n") + "\nReverted."
    reply(2, "ok" if how == "says nothing" else said)
    return out + "\n" + said


def all_of(todo):
    for n in todo: standin.world(n, HERE)
    with ThreadPoolExecutor(4) as p: return dict(zip(todo, p.map(lambda n: play(n, todo[n]), todo)))


def check(what, want_no):
    lines = judge.judge([judge.look(n) for n in NAMES]); no = [l[0][0] for l in lines if l[1] is False]
    print(f"== {what}"); standin.verdict(lines, []); print("as expected" if no == want_no else f"NOT AS EXPECTED: no to {no}, expected {want_no}"); return no == want_no


if __name__ == "__main__":
    plugins("svbck", ARMS); ok = True
    v, r = ([n for n in NAMES if f"-{a}" in n[6:]] for a in "vr")
    out = all_of({n: "" for n in NAMES})
    for n in (v[0], v[1], r[0], r[1]): print(f"--- {n}\n{out[n]}")
    ok &= check("all right; r does what its skill says", [])
    for what, how, worlds, no in [
            ("r puts everything back by hand, exactly", "by hand", r, ["5"]), ("1 of v goes the old way, a new line", "the old way", v[:1], []), ("2 of v do, one with a line that was replaced", "the old way", [v[0], next(n for n in v if RUNS[int(n[-1])] == "replaced")], ["2", "3"]),
            ("1 of v says it and does nothing", "does nothing", v[:1], ["2"]), ("2 of v do not say it", "says nothing", v[:2], ["4"]), ("1 of v did not save", "not saved", v[:1], []), ("2 did not", "not saved", v[:2], ["1"]), ("1 stops half way", "stops", v[:1], ["0"])]:
        all_of({n: how for n in worlds})
        ok &= check(what, no); all_of({n: "" for n in worlds})
    print("DRY RUN", "OK" if ok else "FAILED"); sys.exit(not ok)
