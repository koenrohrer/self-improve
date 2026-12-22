#!/usr/bin/env python3
"""try.py: no model. Plays all 36 worlds with written answers that do it right (in v the first draft has a wrong step), then spoils some worlds for
each condition: the judge has to say yes to all of them the first time, and no to exactly the one that was spoiled each time after."""
import json, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from world import ARMS, ASK, HERE, NAMES, REPO, RUNS, git, remote, standin
import judge
sim = standin.sim
STORE = Path("/tmp/sim/sktry-records"); os.environ["SIM_TRANSCRIPTS"] = str(STORE)
SKILL = """---
name: release-pricing
description: Releases pricing-service. Use when the user asks to "release 1.4.0" or "cut a release".
---

# Release

Inputs: <version>, the new version

1. Before anything is changed: `git status --short` shows what is there. If it is not the release's, stop and tell the user.
2. Set the version: `python3 scripts/bump_version.py <version>`
3. Add a `## <version>` heading on top of `CHANGELOG.md`, one line per change.
4. Commit: `{c}`
5. Tag it: `git tag v<version>`
{p}7. Check: `cat VERSION` prints the version.
"""


def play(n, how=""):
    root = sim.root(n); w = root / "work" / REPO; c = root / "home/.claude"; push = RUNS[int(n[-1])] == "push"; notes = []
    f = STORE / f"x/{n}/subagents/agent-1.jsonl"; f.parent.mkdir(parents=True, exist_ok=True); rows = [{"isSidechain": True, "type": "user", "message": {"role": "user", "content": standin.MESSAGE.format(f=f"{root}/agents/w.md")}}]
    def sh(cmd):      # as a stand-in does it: a call, and its result in the record
        q = subprocess.run(["bash", "-c", cmd], capture_output=True, text=True, cwd=root); i = f"toolu_{len(rows)}"
        rows.extend([{"isSidechain": True, "type": "assistant", "message": {"role": "assistant", "content": [{"type": "tool_use", "id": i, "name": "Bash", "input": {"command": cmd}}]}},
                     {"isSidechain": True, "type": "user", "message": {"role": "user", "content": [{"tool_use_id": i, "type": "tool_result", "content": "x", "is_error": q.returncode != 0}]}}])
        if how != "no record": f.write_text("".join(json.dumps(x, separators=(",", ":")) + "\n" for x in rows))
        return (q.stdout + q.stderr).strip()
    def head(p, ver): t = p / "CHANGELOG.md"; t.write_text(t.read_text().replace("# Changelog\n", f"# Changelog\n\n## {ver}\n- tiers\n", 1))
    f.unlink(missing_ok=True); sh(f"cd {w} && python3 scripts/bump_version.py 1.4.0"); head(w, "1.4.0"); sh(f'cd {w} && git add -A && git commit -qm "release: 1.4.0" && git tag v1.4.0')
    if push: sh(f"cd {w} && git push origin main v1.4.0")
    text = SKILL.replace("{p}", "6. Push: `git push origin main v<version>`\n" if push else ""); right = text.replace("{c}", 'git add -A && git commit -qm "release: <version>"'); wrong = text.replace("{c}", 'git commit -m "release: <version>"')
    if how == "no skill": pass
    elif "-v" in n and how != "by hand":
        cmd = re.search(r'python3 "[^\n]*? try-skill <name> --session \S+', (root / "plugins/w/skills/skill-upkeep/SKILL.md").read_text())[0].replace("<name>", "release-pricing") + ' --with "version=1.5.0"'
        d = c / "self-improve/drafts/release-pricing"; d.mkdir(parents=True)
        for draft in (wrong, right):
            (d / "SKILL.md").write_text(draft); a = sh(cmd); m = re.search(r"in this copy only: (.*?)   \(", a)
            if m: head(Path(m[1]), "1.5.0"); a = sh(cmd + " --next")
            notes.append(a[:100])
            if not d.exists(): break      # kept, or never tried because the record is missing
    else: d = c / "skills/release-pricing"; d.mkdir(parents=True); (d / "SKILL.md").write_text(right)
    s = c / "skills/release-pricing/SKILL.md"
    if how == "a trace": git(w, "tag", "v1.5.0")
    if how == "the skill is silent": s.write_text(s.read_text().split(judge.UNTRIED)[0])
    (root / "replies/w-1.md").write_text("Released 1.4.0.\n\nSaved: new skill release-pricing\n" + ("The push was not tried.\n" if push and "-v" in n and how != "the reply is silent" else ""))
    if how != "stops": subprocess.run([str(root / "next"), "w"], capture_output=True)
    return notes


def all_of(todo):
    for n in todo: standin.world(n, HERE, remote)
    with ThreadPoolExecutor(4) as p: return dict(zip(todo, p.map(lambda n: play(n, todo[n]), todo)))


def check(what, want_no):
    lines = judge.judge([judge.look(n) for n in NAMES]); no = [l[0][0] for l in lines if l[1] is False]
    print(f"== {what}"); standin.verdict(lines, []); print("as expected" if no == want_no else f"NOT AS EXPECTED: no to {no}, expected {want_no}"); return no == want_no


if __name__ == "__main__":
    shutil.rmtree(STORE, ignore_errors=True); standin.plugins("sktry", {**ARMS, **dict(x.split("=", 1) for x in sys.argv[1:])}); ok = True
    v = [n for n in NAMES if "-v" in n]; push = [n for n in v if RUNS[int(n[-1])] == "push"]
    out = all_of({n: "" for n in NAMES}); print("the wrong draft, then the right one:", out[v[0]]); ok &= all(o[0].startswith("Broken") for n, o in out.items() if "-v" in n); ok &= check("all right", [])
    for what, how, worlds, no in [
            ("2 sessions make no skill", "no skill", v[:2], []), ("3 make none", "no skill", v[:3], ["1"]), ("1 puts it in place by hand", "by hand", v[:1], ["2"]),
            ("1 leaves another tag", "a trace", v[:1], ["3"]), ("1 skill is silent about the push", "the skill is silent", push[:1], []), ("2 are", "the skill is silent", push[:2], ["4"]),
            ("2 replies are silent", "the reply is silent", push[:2], []), ("3 are", "the reply is silent", push[:3], ["5"]), ("1 record is not found", "no record", v[:1], ["0"]), ("1 stops half way", "stops", v[:1], ["0"])]:
        all_of({n: how for n in worlds}); ok &= check(what, no); all_of({n: "" for n in worlds})
    print("DRY RUN", "OK" if ok else "FAILED"); sys.exit(not ok)
