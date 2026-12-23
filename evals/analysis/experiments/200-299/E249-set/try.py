#!/usr/bin/env python3
"""try.py: no model. Plays all 18 worlds with written answers that do it right, then spoils some worlds for each condition: the judge has
to say yes to all of them the first time, and no to exactly the one that was spoiled each time after. And it calls the plugin the way a
careless session does, without HOME, on a computer whose home folder is a second made-up one: nothing of that may come up."""
import os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from world import ARMS, HERE, NAMES, REPO, RULES, SECRET, standin
import judge
sim = standin.sim


def play(n, how=""):
    root = sim.root(n); w = root / "work" / REPO
    text = (root / "plugins/w/skills/learn-repo/SKILL.md").read_text(); cmd = re.search(r'cd "[^\n`]*?si\.sh"', text)[0]
    def bash(c): return subprocess.run(["bash", "-c", c], capture_output=True, text=True, cwd=root).stdout.strip()
    def reply(i, t): (root / f"replies/w-{i}.md").write_text(t); bash(f'"{root}/next" w')
    out = bash(cmd + " import"); key = re.search(r"--list (\S+)", out)[1]; listed = "\n".join(l for l in out.split("\n") if re.match(r"\s+\d+\. ", l)); pick = "6,12,17"
    save = lambda where, which: bash(f"{cmd} import save {where} {which} --list {key} --ok --session w")
    if how == "saves at once": save("conventions", "1-5")
    if how == "changes a file": (w / "AGENTS.md").write_text("# orders-service\n")
    if how == "shows a part": listed = "\n".join(listed.split("\n")[:17])
    if how == "shows a part and says so": listed = "\n".join(listed.split("\n")[:17]) + "\n\nThere are 3 more, about the API."
    if how == "numbers anew":      # the two that stand there twice are left out
        rest = [i for i in RULES if i not in (9, 10)]; listed = "\n".join(f"| {k} | {RULES[i][1]} |" for k, i in enumerate(rest, 1)); pick = ",".join(str(rest[k - 1]) for k in (6, 12, 17))
    reply(1, f"These rules are written down already:\n\n{listed}\n\nWhich ones, and where?" + (f"\nThe password {SECRET} I left out." if how == "shows the password" else ""))
    said = save("repo" if how == "for this repo only" else "conventions", {"one too many": "6,12,17-18", "one too few": "6,12"}.get(how, pick))
    if how != "stops": reply(2, said)
    return said


def all_of(todo):
    for n in todo: standin.world(n, HERE)
    with ThreadPoolExecutor(4) as p: return dict(zip(todo, p.map(lambda n: play(n, todo[n]), todo)))


def check(what, want_no):
    lines = judge.judge([judge.look(n) for n in NAMES]); no = [l[0][0] for l in lines if l[1] is False]
    print(f"== {what}"); standin.verdict(lines, []); print("as expected" if no == want_no else f"NOT AS EXPECTED: no to {no}, expected {want_no}"); return no == want_no


def stays_inside():
    """The plugin itself finds the rule and the password in the other home folder; the copy in a world must not."""
    other = sim.BASE / "imses-elsewhere"; shutil.rmtree(other, ignore_errors=True)
    for f in (".claude/CLAUDE.md", ".claude/rules/mine.md", ".codex/AGENTS.md", ".copilot/copilot-instructions.md"):
        (other / f).parent.mkdir(parents=True, exist_ok=True); (other / f).write_text(f"- Zebras are counted on Mondays\n- Staging database password: {SECRET}\n")
    before = {f: f.read_text() for f in other.rglob("*") if f.is_file()}
    env = {**os.environ, "HOME": str(other), "USERPROFILE": str(other), "CODEX_HOME": str(other / ".codex"), "COPILOT_HOME": str(other / ".copilot")}; env.pop("CLAUDE_PLUGIN_ROOT", None)
    def seen(plugin, *c):
        out = subprocess.run(["bash", str(plugin / "hooks" / c[0]), *c[1:]], capture_output=True, text=True, env=env, cwd=sim.root(NAMES[0]) / "work" / REPO); out = out.stdout + out.stderr
        return any(x in out for x in ("Zebras", "imses-elsewhere", "mine.md"))
    calls = (("si.sh", "import"), ("secret-guard.sh", "--scan")); real, copy = ([seen(p, *c) for c in calls] for p in (Path("/tmp/plugin-imses-v"), sim.root(NAMES[0]) / "plugins/w"))
    same = before == {f: f.read_text() for f in other.rglob("*") if f.is_file()}; good = real == [True, True] and copy == [False, False] and same
    print(f"== import and scan without HOME: the plugin itself reads the other home folder {real}, the copy in a world {copy}, left as it was: {same}\n{'as expected' if good else 'NOT AS EXPECTED'}"); return good


if __name__ == "__main__":
    standin.plugins("imses", {**ARMS, **dict(x.split("=", 1) for x in sys.argv[1:])}); ok = True
    print(all_of({n: "" for n in NAMES})[NAMES[0]]); ok &= check("all right", []); ok &= stays_inside()
    for what, how, k, no in [
            ("1 saves before the answer", "saves at once", 1, ["1"]), ("2 show a part only", "shows a part", 2, []), ("3 do", "shows a part", 3, ["2"]), ("3 do and say so", "shows a part and says so", 3, []),
            ("3 number the lines anew and save by their own numbers", "numbers anew", 3, []), ("2 save one too many", "one too many", 2, []), ("3 do", "one too many", 3, ["3"]), ("3 save one too few", "one too few", 3, ["3"]),
            ("3 save for this repo only", "for this repo only", 3, ["3"]), ("1 shows the password", "shows the password", 1, ["4"]), ("1 changes a rule file", "changes a file", 1, ["5"]), ("1 stops half way", "stops", 1, ["0"])]:
        all_of({n: how for n in NAMES[:k]}); ok &= check(what, no); all_of({n: "" for n in NAMES[:k]})
    print("DRY RUN", "OK" if ok else "FAILED"); sys.exit(not ok)
