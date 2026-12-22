"""Checks for experiment 139's variant (a short cue for another told line later in a session). Usage:
  python3 E139-checks.py <variant plugin dir> <released plugin dir>"""
import json, os, subprocess, sys, tempfile, time
from pathlib import Path
V, R = Path(sys.argv[1]), Path(sys.argv[2])
HEAD = "<!-- managed by self-improve -->\n"
res = []
def ok(name, cond, detail=""):
    res.append(bool(cond)); print(("ok   " if cond else "FAIL ") + name + ("" if cond else "  " + str(detail)[:400]))
LINES = ["Stand-up is at 09:30 in the blue room", "The demo is on Friday afternoon in the atrium", "Budget increases are approved by Sam Okafor", "Invoices go out on the first Monday"]
def world():
    root = Path(tempfile.mkdtemp(prefix="e139c-")); c = root / "home/.claude"
    (c / "rules").mkdir(parents=True); (c / "self-improve").mkdir()
    (c / "self-improve/settings.md").write_text("mode: auto\ncap: 30\npage_refresh: on\nsecret_guard: on\n")
    (c / "rules/self-improve-state.md").write_text("<!-- self-improve state: bookkeeping, not notes -->\n# self-improve state\n- cleanup_due: 2099-01-01 (x)\n- digest_due: 2099-01-01 (x)\n")
    (c / "rules/team.md").write_text(HEAD + "# Team\n" + "".join(f"- {l} (2027-01, told by user)\n" for l in LINES))
    (root / "proj/.git").mkdir(parents=True)
    return root
def hook(plugin, root, prompt, sid="s1"):
    env = {"HOME": str(root / "home"), "PATH": os.environ["PATH"], "CLAUDE_PLUGIN_ROOT": str(plugin), "SELF_IMPROVE_TODAY": "2027-03-01"}
    return subprocess.run(["/bin/bash", str(plugin / "hooks/si.sh"), "prompt"], input=json.dumps({"session_id": sid, "cwd": str(root / "proj"), "prompt": prompt}), capture_output=True, text=True, env=env).stdout
FULL = 'This request shares words with a line the user told you ("'
SHORT = 'This request shares words with another line the user told you ("'
P = ["write the invite for the stand-up in the blue room", "who has to sign off budget increases, and are they approved yet?", "book the atrium for the demo on Friday", "when do the invoices go out, which Monday?"]
w, wr = world(), world()
a1, r1 = hook(V, w, P[0]), hook(R, wr, P[0])
ok("the first cue of a session is the released one, byte for byte", a1.replace(str(V), "P") == r1.replace(str(R), "P") and FULL + LINES[0] in a1, (a1, r1))
a2, r2 = hook(V, w, P[1]), hook(R, wr, P[1])
ok("a later request that touches another told line gets the short cue, with that line quoted", SHORT + LINES[2] + '")' in a2 and FULL not in a2, a2)
ok("the released hook says nothing the second time", "told you" not in r2, r2)
ok("the short cue names the command with the plugin's own path", f'first run `bash "{V}/hooks/si.sh" told` in the repo and compare' in a2, a2)
ok("the short cue says: only where the repo gives another value, say both and ask, leaving the line; otherwise say nothing", "only where the repo gives another value, say what the note says and what the repo says and ask which holds, leaving the line as it is; otherwise say nothing about this check or the line." in a2, a2)
ok("the short cue is one line", a2.count("\n") == 1 and a2.startswith("self-improve:"), repr(a2[:60]))
ok("a request that touches a line already quoted gets no cue", "told you" not in hook(V, w, "move the stand-up in the blue room to ten"))
ok("nor does one that touches the second quoted line again", "told you" not in hook(V, w, "are budget increases approved by the same person as last year?"))
a3 = hook(V, w, P[2])
ok("a third told line gets the short cue", SHORT + LINES[1] + '")' in a3, a3)
ok("three cues a session at most: a fourth told line gets none", "told you" not in hook(V, w, P[3]))
mark = (w / "home/.claude/self-improve/sessions/s1.told").read_text().splitlines()
ok("the session's marker holds the three quoted lines, one a line", mark == [LINES[0], LINES[2], LINES[1]], mark)
ok("another session starts with the full cue", FULL + LINES[3] in hook(V, w, P[3], sid="s2"))
w2 = world(); (w2 / "home/.claude/self-improve/sessions").mkdir(); (w2 / "home/.claude/self-improve/sessions/s1.told").write_text("")
a = hook(V, w2, P[1])
ok("an empty marker left by 0.2.101 counts as one cue given: the next told line gets the short form", SHORT + LINES[2] in a and (w2 / "home/.claude/self-improve/sessions/s1.told").read_text() == LINES[2] + "\n", a)
w3, w4 = world(), world(); hook(V, w3, P[0]); hook(R, w4, P[0])
a, b = hook(V, w3, "list the files in this folder"), hook(R, w4, "list the files in this folder")
ok("a later request that touches no told line: the output is the released hook's, byte for byte", a.replace(str(V), "P") == b.replace(str(R), "P"), (a, b))
w5 = world(); hook(V, w5, P[0]); t0 = time.time()
for i in range(20): hook(V, w5, f"list the files in folder {i}", sid="s1")
ms = (time.time() - t0) / 20 * 1000
ok(f"later requests of a session that has been cued stay fast ({ms:.0f} ms a call)", ms < 80)
print(f"{sum(res)}/{len(res)} passed"); sys.exit(0 if all(res) else 1)
