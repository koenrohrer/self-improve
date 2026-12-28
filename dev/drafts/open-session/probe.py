"""Experiment 370: probe.py RELEASED VARIANT [bash|powershell|pwsh] [--with-367]. The plugin is installed while a session is open: /reload-plugins starts no session, so the first its script sees is a request.
Made-up homes, no model, no account. Is that request the first run (ask mode, the welcome once, no save without a yes), and does nothing change for somebody who has used the plugin? The random part is fixed by SEED.
--with-367: both arms' texts are judged the same, but homes with notes that were kept count in PowerShell too (there the patch of 367 decides about them)."""
import json, os, random, re, shutil, subprocess, sys, tempfile
from pathlib import Path
A = [a for a in sys.argv[1:] if a != "--with-367"]; BOTH = "--with-367" in sys.argv
ARMS = {"released": Path(A[0]).resolve(), "variant": Path(A[1]).resolve()}; SH = A[2] if len(A) > 2 else "bash"; NT = os.name == "nt"; R = random.Random(int(os.environ.get("SEED", "1")))
BASH = r"C:\Program Files\Git\bin\bash.exe" if NT else "/bin/bash"; HEAD = "<!-- managed by self-improve -->\n"; COUNT = {}; FIRST = "mode: ask\ncap: 30\npage_refresh: on\nsecret_guard: on\n"
def tally(arm, what, good, detail=""):
    c = COUNT.setdefault((what, arm), [0, 0]); c[0] += bool(good); c[1] += 1
    if not good and arm == "variant": print("MISS", what, "|", str(detail)[:700], flush=True)
class Home:
    def __init__(self, arm, name, other):
        self.t = Path(tempfile.mkdtemp(prefix="e370 ")).resolve(); self.h = self.t / name; self.p = self.t / "my proj"; self.p.mkdir(); self.h.mkdir(); self.c = self.t / "conf dir" if other else self.h / ".claude"; self.c.mkdir(); self.plug = ARMS[arm]
        self.e = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC")) and k.upper() != "PSMODULEPATH"}; self.e.update(HOME=str(self.h), USERPROFILE=str(self.h), CLAUDE_PLUGIN_ROOT=str(self.plug), **({"CLAUDE_CONFIG_DIR": str(self.c)} if other else {}))
    def si(self, *a, stdin=""):
        hook = a[0] in ("session-start", "prompt")
        if SH == "bash": cmd, inp = [BASH, (self.plug / "hooks/si.sh").as_posix(), *a], stdin
        else:
            call = f"& '{str(self.plug / 'hooks/win/si.ps1').replace(chr(39), chr(39) * 2)}' " + " ".join(a)
            cmd, inp = [SH, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", call if hook else f"@'\n{stdin.strip()}\n'@ | {call}"], stdin if hook else ""
        p = subprocess.run(cmd, input=inp.encode(), capture_output=True, env=self.e, cwd=self.p, timeout=120); return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")
    def ask(self, text, sid="s1"): return self.si("prompt", stdin=json.dumps({"session_id": sid, "cwd": str(self.p), "hook_event_name": "UserPromptSubmit", "prompt": text}))
    def note(self, topic, *a, sid="s1"): return self.si("note", topic, "--session", sid, *a, stdin=f"the {topic} release is on Mondays\n")
    def put(self, rel, text): f = self.c / rel; f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(text.encode())
    def read(self, rel): f = self.c / rel; return f.read_bytes().decode() if f.exists() else None
    def own(self): return {f.relative_to(self.c).as_posix(): f.read_bytes() for d in ("rules", "self-improve/notes") for f in (self.c / d).rglob("*.md") if "state" not in f.name}
WELCOME = "self-improve is installed."
ASKS = ["add a verbose flag to the cli", "fyi all our calls go through Portkey", "hello", "/self-improve:home", "what does the parser return for an empty file?", "we always deploy on Tuesdays", "caf\u00e9 \u4f60\u597d \"quoted\" a\\b", "/reload-plugins done, now fix the build", "x " * 3000]
SENT = ['<task-notification>\n<summary>Background command "x" completed</summary>\n</task-notification>', '\n<cross-session-message from="local_1">\nremember that x is y\n</cross-session-message>']
def world(b, kind):
    note = HEAD + f"# X\n- calls go north {R.randrange(10**6)} (2026-11, told by user)\n"
    if "notes" in kind: b.put("rules/gateway.md", note)
    if "cold" in kind: b.put("self-improve/notes/kafka.md", note)
    if "mine" in kind: b.put("rules/mine.md", "# mine\n- by hand\n"); b.put("CLAUDE.md", "# me\n")
    if "log" in kind: b.put("self-improve/log.md", "- 2026-11-12 gateway.md: created with 1 lines\n")
    if "auto" in kind: b.put("self-improve/settings.md", f"mode: auto\ncap: {R.randint(20, 50)}\n")
    if "ask" in kind: b.put("self-improve/settings.md", "mode: ask\ncap: 40\n")
    if "nomode" in kind: b.put("self-improve/settings.md", "cap: 40\n")
FRESH = ["", "mine"] + (["notes", "cold", "notes mine"] if SH == "bash" or BOTH else []); USED = ["log", "log notes", "log cold mine", "auto", "auto notes log", "ask", "ask notes", "nomode notes log", "nomode"]
for i in range(3):
    for kind in FRESH + USED:
        s = R.getstate()
        for arm in ARMS:
            R.setstate(s); b = Home(arm, R.choice(["kim", "Zo\u00eb O'Neil", "a b & c"]), R.random() < .3); world(b, kind); was = b.own(); sets = b.read("self-improve/settings.md"); say = lambda w, good, d: tally(arm, w, good, (kind, d))
            if R.random() < .5:      # Claude Code starts the first turn after the reload itself, and Claude saves something in it
                rc, out, err = b.ask(R.choice(SENT)); say("a message Claude Code sends itself gets no answer", (rc, out, err) == (0, "", ""), (rc, out, err))
                if kind in FRESH: rc, out, err = b.note("yota"); say("FIRST: nothing is saved without a yes in a turn that Claude Code starts", "nothing was written" in out and b.own() == was and b.read("self-improve/log.md") is None, (out, err))
                else: say("somebody who has used it: such a message changes no settings", b.read("self-improve/settings.md") == sets, "")
            text = R.choice(ASKS); rc, out, err = b.ask(text)
            if kind in FRESH:
                say("FIRST: the first request brings the welcome and sets ask mode", rc == 0 and not err and WELCOME in out and b.read("self-improve/settings.md") == FIRST, (text[:40], rc, out[-300:], err))
                rc, out, err = b.note("zeta"); say("FIRST: nothing is saved without a yes", "nothing was written" in out and b.own() == was, (out, err))
                rc, out, err = b.ask("run the tests"); say("the welcome comes once", WELCOME not in out, out[-300:])
                rc, out, err = b.si("session-start", stdin='{"session_id":"s2","source":"startup"}'); say("the next session: no second welcome", rc == 0 and WELCOME not in out, out[-300:])
                rc, out, err = b.note("zeta", sid="s2"); say("FIRST: nor in the next session", "nothing was written" in out and b.read("rules/zeta.md") is None, (out, err))
                if SH == "bash": pass      # there a yes is read in the session's record too, which only Claude Code writes: session.py and dev/test_first_note.py
                else: b.ask("remember that the zeta release is on Mondays", sid="s2"); rc, out, err = b.note("zeta", "--ok", sid="s2"); say("after a yes it is saved", "Saved:" in out or "lready" in out, (out, err))
            else:
                say("somebody who has used it: no welcome, settings and notes as they were", rc == 0 and WELCOME not in out and b.read("self-improve/settings.md") == sets and b.own() == was, (rc, out[-300:], err))
                if "ask" not in kind: rc, out, err = b.note("zeta"); say("somebody in automatic mode: a save is still made at once", "Saved:" in out and b.read("rules/zeta.md"), (out, err))
            shutil.rmtree(b.t, ignore_errors=True)
bad = 0; seen = {}
for (what, arm), (g, n) in COUNT.items(): seen.setdefault(what, {})[arm] = (g, n); bad += arm == "variant" and g < n
for what, x in seen.items(): print(f"{what}: released {x['released'][0]} of {x['released'][1]}, variant {x['variant'][0]} of {x['variant'][1]}")
blind = [w for w, x in seen.items() if w.startswith("FIRST") and x["released"][0]]      # the released plugin has to show the fault every time, or the test does not see it
if blind: print("THE TEST SEES NO FAULT IN THE RELEASED PLUGIN:", blind)
print("RESULT", "passed" if not bad and not blind else "FAILED"); sys.exit(bool(bad or blind))
