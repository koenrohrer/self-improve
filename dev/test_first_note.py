#!/usr/bin/env python3
"""From install to a first saved, useful note: how many things does a new user do? Run: python3 dev/test_first_note.py
Everything the plugin does is run as an install runs it, in a throwaway home folder. What Claude does in between (read the hook's line, choose the topic, run the note command)
is played here by the shortest obedient reading of that line, so this counts what the plugin asks of a user, not how often a model gets it right. PLUGIN=<folder> checks another copy."""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
NT = os.name == "nt"; BASH = "/bin/bash" if not NT else os.environ.get("TEST_BASH", r"C:\Program Files\Git\bin\bash.exe")
SRC = Path(os.environ.get("PLUGIN") or Path(__file__).resolve().parent.parent / "plugin").resolve(); TOP = Path(tempfile.mkdtemp(prefix="first-")).resolve(); results = []
def ok(name, cond, detail=""): results.append((name, bool(cond), str(detail)))

class User:
    """Someone who has never used the plugin. steps: what they had to do themselves."""
    n = 0
    def __init__(self):
        User.n += 1; self.lang = {} if User.n % 2 else {"LANG": "en_US.UTF-8"}      # every other one as in a Mac's own terminal, where the old bash counts letters and not bytes
        self.d = Path(tempfile.mkdtemp(dir=TOP)); self.home = self.d / "home"; self.home.mkdir(); self.proj = self.d / "work"; self.proj.mkdir(); self.steps = []; self.c = self.home / ".claude"; self.n = 0; self.bad = ""
    def run(self, args, text):
        e = {"HOME": str(self.home), "PATH": os.environ["PATH"], "CLAUDE_PLUGIN_ROOT": self.plugin.as_posix(), "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "SELF_IMPROVE_TODAY": "2026-12-21", **self.lang, **({"USERPROFILE": str(self.home)} if NT else {}), **{k: os.environ[k] for k in ("TEMP", "TMP", "SYSTEMROOT") if k in os.environ}}
        p = subprocess.run([BASH, *args], input=text, capture_output=True, text=True, encoding="utf-8", env=e, cwd=self.proj); self.bad += p.stderr + ("" if p.returncode == 0 else f" exit {p.returncode}"); return p.stdout
    def hooks(self, event, **f):
        return "".join(self.run(["-c", h["command"]], json.dumps({"session_id": f"s{self.n}", "cwd": self.proj.as_posix(), **f})) for g in json.loads((self.plugin / "hooks/hooks.json").read_text(encoding="utf-8"))["hooks"][event] for h in g["hooks"] if not h.get("async"))
    def install(self):      # what `claude plugin install` leaves behind: a copy of plugin/ and nothing else
        self.steps.append("install"); self.plugin = self.c / "plugins/cache/self-improve"; shutil.copytree(SRC, self.plugin)
    def session(self): self.steps.append("open a session"); self.n += 1; return self.hooks("SessionStart", source="startup")
    def say(self, text):
        f = self.c / f"projects/work/s{self.n}.jsonl"; f.parent.mkdir(parents=True, exist_ok=True)      # Claude Code's own record of the session: in ask mode the plugin reads there what the user said
        with f.open("a", encoding="utf-8") as o: o.write(json.dumps({"type": "user", "message": {"role": "user", "content": text}}, ensure_ascii=False, separators=(",", ":")) + "\n")
        self.steps.append(text); return self.hooks("UserPromptSubmit", prompt=text)
    def note(self, topic, fact, *more): return self.run([(self.plugin / "hooks/si.sh").as_posix(), "note", topic, "--session", f"s{self.n}", *more], fact + "\n")
    def notes(self): return {p.name: p.read_text(encoding="utf-8") for p in (self.c / "rules").glob("*.md") if not p.name.startswith("self-improve-")} if (self.c / "rules").exists() else {}

def first_note(ask, topic, fact):
    """Install, open a session, say it; then what the hook's line leads to. -> the user, what the hook said, what the note command printed"""
    u = User(); u.install(); start = u.session(); line = u.say(ask)
    todo = "save it with the capture-knowledge skill" in line
    out = u.note(topic, fact, *(["--ok"] if "`--ok` for what they asked" in line else [])) if todo else ""
    if "Proposed:" in out: u.say("yes"); out = u.note(topic, fact, "--ok")      # one more thing for the user to do
    return u, start, line, out

ASKS = [("remember that we deploy from the release branch", "releases", "We deploy from the release branch"), ("Remember: all our LLM calls go through Portkey.", "portkey", "All our LLM calls go through Portkey"),
    ("please remember that I prefer short answers", "working-style", "The user prefers short answers"), ("remember we never push to main on a Friday", "git", "Never push to main on a Friday"), ("Please, remember that the staging database is reset every night", "databases", "The staging database is reset every night"),
    ("remember this: tickets are written as OPS-123", "tickets", "Tickets are written as OPS-123"), ("REMEMBER THAT our invoices are in euros", "invoices", "Our invoices are in euros"), ("remember that every new service needs an owner in owners.yml", "services", "Every new service needs an owner in owners.yml"),
    ("ok, remember that the \"blue\" cluster is production", "clusters", "The \"blue\" cluster is production"), ("remember that Grüße at the end of a mail stay German", "mail", "Grüße at the end of a mail stay German")]
most = 0
for ask, topic, fact in ASKS:
    u, start, line, out = first_note(ask, topic, fact); most = max(most, len(u.steps)); note = u.notes().get(topic + ".md", "")
    ok(f"at most 3 steps to a saved note: {ask}", len(u.steps) <= 3 and out.startswith(f"Saved: {fact}") and f"- {fact} (2026-12, told by user)" in note and not u.bad, (u.steps, line[:900], out, u.bad))
    ok(f"no check of the install failed, and none is asked for: {ask}", "Check failed" not in start and "doctor" not in start.split("self-improve is installed.")[-1] and "self-improve is installed." in start, start)
    n = len(u.steps); again = u.session(); line = u.say("bump the version and tell the team"); loaded = "working-style" == topic or f"saved notes on {topic}" in line
    ok(f"useful: it is in the folder every session loads, and the next session is told of it: {ask}", note.startswith("<!-- managed by self-improve") and "self-improve is installed." not in again and loaded, line)
    u.say("undo that"); gone = u.run([(u.plugin / "hooks/si.sh").as_posix(), "undo", "--session", f"s{u.n}"], ""); ok(f"one step back takes it away: {ask}", fact not in "".join(u.notes().values()), gone)
print(f"steps from install to the first saved note: {most} ({', '.join(['install', 'open a session', 'say it', 'say yes'][:most])})")

# ---------- ask mode still asks for everything else ----------
for text in ("fyi we deploy from the release branch", "we always deploy from the release branch", "remember to add a test for the parser", "do you remember that we deploy from the release branch?", "remember that we deploy from the release branch?", "I can't remember that command, look it up", "the docs say: remember that we deploy from the release branch",
             "remember the parser bug from yesterday? it is back", "remember that time we broke staging? same again", "remember that bug in the parser, it is back", "remember my last question and answer it again", "remember all the files you changed and list them", "remember the old layout, it was better",
             "remember that I'm away on Friday, so finish it today", "remember that for now we deploy from the release branch", "remember I am in a hurry", "remember when we moved to pnpm"):
    u = User(); u.install(); u.session(); line = u.say(text); out = u.note("releases", "We deploy from the release branch")
    ok(f"no request to remember, so it is proposed and nothing is written: {text}", "`--ok` for what they asked" not in line and out.startswith("Proposed:") and u.notes() == {}, line)
u = User(); u.install(); u.session(); u.say("hello"); (u.c / "self-improve/settings.md").write_text("mode: auto\n"); line = u.say("remember that we deploy from the release branch")
ok("in auto mode the line is as it was", "ask mode" not in line and "save it with the capture-knowledge skill, in this same turn" in line, line)
u = User(); u.install(); u.session(); word = "gh" + "p_" + "Ab3" * 12; u.say("remember that the token is " + word); out = u.note("tokens", "The token is " + word, "--ok")
ok("a secret is refused, also when the user asks for it to be remembered", out.startswith("Not saved:") and word not in out and u.notes() == {}, out.replace(word, "..."))
u = User(); u.install(); u.session(); u.say("remember that we deploy from the release branch"); u.note("releases", "We deploy from the release branch", "--ok"); u.session(); line = u.say("remember that we deploy from main"); old = u.notes()
out = u.note("releases", "We deploy from main", "--replace", "release branch", "--ok"); ok("another line the user told before is not replaced on the strength of it: that still waits for their answer", "`--ok` for what they asked" in line and out.startswith("Not changed:") and u.notes() == old, (line, out))
u = User(); u.install(); u.session(); w = u.say("hello")
ok("the welcome names the one sentence that saves something, and that other saves wait", "remember that ..." in w and "Before any other save it asks." in w and "except what the user asks in so many words to have remembered" in w, w)

shutil.rmtree(TOP, ignore_errors=True); bad = [r for r in results if not r[1]]
for n, _, d in bad: print("FAIL", n, "\n    ", d[:1500].encode("ascii", "backslashreplace").decode())
print(f"{len(results) - len(bad)}/{len(results)} passed"); sys.exit(bool(bad))
