"""Checks for experiment 138's variant (the reworded told cue). Usage:
  python3 E137-checks.py <variant plugin dir> <released plugin dir>
The cue's other behaviour (when it fires, once a session, the cache) is covered by the cue checks of
dev/test_si.py, which are run against the variant with the cue's first words changed."""
import json, os, subprocess, sys, tempfile
from pathlib import Path
V, R = Path(sys.argv[1]), Path(sys.argv[2])
HEAD = "<!-- managed by self-improve -->\n"
res = []
def ok(name, cond, detail=""):
    res.append(bool(cond)); print(("ok   " if cond else "FAIL ") + name + ("" if cond else "  " + str(detail)[:300]))
def world():
    root = Path(tempfile.mkdtemp(prefix="e137c-")); c = root / "home/.claude"
    (c / "rules").mkdir(parents=True); (c / "self-improve").mkdir()
    (c / "self-improve/settings.md").write_text("mode: auto\ncap: 30\npage_refresh: on\nsecret_guard: on\n")
    (c / "rules/self-improve-state.md").write_text("<!-- self-improve state: bookkeeping, not notes -->\n# self-improve state\n- cleanup_due: 2099-01-01 (x)\n- digest_due: 2099-01-01 (x)\n")
    (c / "rules/team.md").write_text(HEAD + "# Team\n- Stand-up is at 09:30 in the blue room (2027-01, told by user)\n- The demo is on Friday afternoon (2027-01, told by user)\n")
    (root / "proj/.git").mkdir(parents=True)
    return root
def hook(plugin, root, prompt, sid="s1"):
    env = {"HOME": str(root / "home"), "PATH": os.environ["PATH"], "CLAUDE_PLUGIN_ROOT": str(plugin), "SELF_IMPROVE_TODAY": "2027-03-01"}
    return subprocess.run(["/bin/bash", str(plugin / "hooks/si.sh"), "prompt"], input=json.dumps({"session_id": sid, "cwd": str(root / "proj"), "prompt": prompt}), capture_output=True, text=True, env=env).stdout
w = world(); out = hook(V, w, "write the invite for the stand-up in the blue room")
ok("the cue fires and says the request shares words with a told line", 'This request shares words with a line the user told you ("Stand-up is at 09:30 in the blue room"' in out, out)
ok("it does not say the request touches the line", "This request touches" not in out)
ok("the command is to be run when the request needs what the line says", "If the request needs what such a line says, first run `bash \"" + str(V) + "/hooks/si.sh\" told` in the repo" in out, out)
ok("only where the repo gives another value: do the task, say both, ask, leave the line", "Only where the repo gives another value than a line the user told you: do the task, say in your reply what the note says and what the repo says, and ask which holds; leave that line as it is until they answer." in out)
ok("where nothing differs or the line has no bearing, nothing is said", "Where nothing differs, or the told line has no bearing on the request, say nothing about this check or the line in your reply." in out)
ok("a found line is not the user's and is corrected now, without asking", "A line marked found by Claude is not the user's: when the repo shows that it no longer holds, correct it in the notes now, as usual, without asking." in out)
ok("the sentence about the whole task, which changed nothing in experiment 137, is gone", "Either way do the whole task" not in out and "This is about told lines only" not in out)
ok("the found-line sentence stands before the sentence about saying nothing", out.index("A line marked found by Claude") < out.index("say nothing about this check"))
ok("the user's own new value is their word", "If the user's own message gives the new value, that is their word: update the note as usual." in out)
ok("the hook prints one line", out.count("\n") == 1, repr(out[-80:]))
ok("once a session: the second request gets no cue", "shares words with a line the user told you" not in hook(V, w, "move the stand-up in the blue room to the red room"))
w2, w3 = world(), world()
a, b = hook(V, w2, "list the files in this folder"), hook(R, w3, "list the files in this folder")
ok("no told line touched: the output is the released hook's, byte for byte", a.replace(str(V), "P") == b.replace(str(R), "P"), (a, b))
w4, w5 = world(), world()
a, b = hook(V, w4, "write the invite for the stand-up in the blue room"), hook(R, w5, "write the invite for the stand-up in the blue room")
ok("the released hook fires on the same request (the matcher is unchanged)", "This request touches a line the user told you (\"Stand-up is at 09:30 in the blue room\"" in b and "shares words with" in a)
print(f"{sum(res)}/{len(res)} passed"); sys.exit(0 if all(res) else 1)
