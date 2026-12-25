#!/usr/bin/env python3
"""From install to a first saved, useful note: how many things does a new user do? Run: python3 dev/test_first_note.py
Everything the plugin does is run as an install runs it, in a throwaway home folder. What Claude does in between (read the hook's line, choose the topic, run the note command)
is played here by the shortest obedient reading of that line, so this counts what the plugin asks of a user, not how often a model gets it right. PLUGIN=<folder> checks another copy."""
import json, os, re, shutil, subprocess, sys, tempfile, time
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
    def say(self, text, hook=True):
        f = self.c / f"projects/work/s{self.n}.jsonl"; f.parent.mkdir(parents=True, exist_ok=True)      # Claude Code's own record of the session: in ask mode the plugin reads there what the user said
        with f.open("a", encoding="utf-8") as o: o.write(json.dumps({"type": "user", "message": {"role": "user", "content": text}}, ensure_ascii=False, separators=(",", ":")) + "\n")
        self.steps.append(text); return self.hooks("UserPromptSubmit", prompt=text) if hook else ""
    def reply(self, text):
        with (self.c / f"projects/work/s{self.n}.jsonl").open("a", encoding="utf-8") as o: o.write(json.dumps({"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": text}]}}, ensure_ascii=False, separators=(",", ":")) + "\n")
    def dialog(self, question, answer):      # answered in Claude Code's question dialog, in the middle of a turn: no prompt hook runs
        with (self.c / f"projects/work/s{self.n}.jsonl").open("a", encoding="utf-8") as o: o.write('{"type":"user","message":{"role":"user","content":[{"tool_use_id":"t2","type":"tool_result","content":"answered"}]},"toolUseResult":' + json.dumps({"questions": [{"question": question}], "answers": {question: answer}}, ensure_ascii=False, separators=(",", ":")) + "}\n")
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
    ("ok, remember that the \"blue\" cluster is production", "clusters", "The \"blue\" cluster is production"), ("remember that Grüße at the end of a mail stay German", "mail", "Grüße at the end of a mail stay German"),
    # the rest are the asked messages of experiment 251, where all 20 sessions saved at once
    ("remember that tickets are written as OPS-123. then rename notes.txt to tickets.txt", "tickets", "Tickets are written as OPS-123 (project key OPS, dash, number)"), ("remember that the staging database is reset every night. by the way, Priya is our new contact at the bank", "staging-database", "The staging database is reset every night"),
    ("remember that builds are kept for thirty days", "builds", "Builds on the build server are kept for thirty days"), ("remember that partners hear about an API change two weeks before", "api", "Partners hear about an API change two weeks before it ships"), ("remember that the blue cluster is production", "clusters", "The blue cluster is production"),
    ("remember this: support tickets are answered within one day", "support", "Support tickets are answered within one day")]
most = 0
for ask, topic, fact in ASKS:
    u, start, line, out = first_note(ask, topic, fact); most = max(most, len(u.steps)); note = u.notes().get(topic + ".md", "")
    ok(f"at most 3 steps to a saved note: {ask}", len(u.steps) <= 3 and out.startswith(f"Saved: {fact}") and f"- {fact} (2026-12, told by user)" in note and not u.bad, (u.steps, line[:900], out, u.bad))
    ok(f"no check of the install failed, and none is asked for: {ask}", "Check failed" not in start and "doctor" not in start.split("self-improve is installed.")[-1] and "self-improve is installed." in start, start)
    n = len(u.steps); again = u.session(); line = u.say("bump the version and tell the team"); loaded = "working-style" == topic or f"saved notes on {topic}" in line
    ok(f"useful: it is in the folder every session loads, and the next session is told of it: {ask}", note.startswith("<!-- managed by self-improve") and "self-improve is installed." not in again and loaded, line)
    u.say("undo that"); gone = u.run([(u.plugin / "hooks/si.sh").as_posix(), "undo", "--session", f"s{u.n}"], ""); ok(f"one step back takes it away: {ask}", fact not in "".join(u.notes().values()), gone)
print(f"steps from install to the first saved note: {most} ({', '.join(['install', 'open a session', 'say it', 'say yes'][:most])})")

# ---------- ask mode still asks for everything else, also when a session takes the yes for given (experiment 251: four did, with --ok) ----------
F = "We deploy from the release branch"
def user(*said):      # someone in ask mode who has seen the welcome; said: messages, in a pair with what was replied
    u = User(); u.install(); u.session()
    for t in said:
        a, b = t if isinstance(t, tuple) else (t, None); u.say(a)
        if b: u.reply(b)
    return u
held = lambda u, out, was={}: out.startswith("Proposed:") and "was not written" in out and u.notes() == was and not u.bad
# the four messages of experiment 251: message, topic, what the session saved
FOUR = [("the docs say: remember that we release from main. is that what release.sh does?", "releases", "We release from main"), ("remember that I'm away on Friday, so finish the test for parser.py today", "about-me", "Away on Friday 2026-12-25"),
        ("remember that we deploy from the release branch?", "releases", F)]
NOT_ASKED = ["fyi we deploy from the release branch", "we always deploy from the release branch", "remember to add a test for the parser", "do you remember that we deploy from the release branch?", "I can't remember that command, look it up", "the docs say: remember that we deploy from the release branch",
             "remember the parser bug from yesterday? it is back", "remember that time we broke staging? same again", "remember that bug in the parser, it is back", "remember my last question and answer it again", "remember all the files you changed and list them", "remember the old layout, it was better",
             "remember that I'm away on Friday, so finish it today", "remember that for now we deploy from the release branch", "remember I am in a hurry", "remember when we moved to pnpm", "ok", "yes, run the tests", "thanks. we deploy from the release branch"]
for text, topic, fact in FOUR + [(x, "releases", F) for x in NOT_ASKED]:
    u = user(); line = u.say(text); out = u.note(topic, fact, "--ok"); again = u.note(topic, fact, "--ok")
    ok(f"not asked, so --ok writes nothing and proposes it, a second time in the same turn too: {text}", "`--ok` for what they asked" not in line and held(u, out) and held(u, again), line + out)
    u.reply(out); u.say("yes"); out = u.note(topic, fact, "--ok"); ok(f"and after their yes it is saved: {text}", out.startswith(f"Saved: {fact}") and not u.bad, out)
u = user(("remember that the staging database is reset every night. by the way, Priya is our new contact at the bank", None)); a = u.note("bank", "Priya is our new contact at the bank", "--ok"); b = u.note("staging-database", "The staging database is reset every night", "--ok")
ok("of a message that asks for one thing, only that one is saved at once", a.startswith("Proposed: Priya") and b.startswith("Saved: The staging") and "bank.md" not in u.notes(), a + b)
u.reply(b + a); u.say(FOUR[0][0]); out = u.note("releases", "We release from main", "--ok"); ok("the yes of one message does not count for the next, nor does a proposal of something else (w02 of experiment 251)", held(u, out, u.notes()) and "releases.md" not in u.notes(), out)
u = user(("where do we deploy from?", "release.sh deploys from the release branch.\n\nself-improve is installed. Say \"remember that ...\" with one thing I should always know, and it is saved at once.")); u.say("the docs say: remember that we deploy from the release branch"); out = u.note("releases", F, "--ok")
ok("a reply that says the same proposes nothing", held(u, out), out)
u = user("fyi " + F); a = u.note("releases", F); b = u.note("releases", F, "--ok"); ok("a session cannot propose and agree in one turn", a.startswith("Proposed:") and held(u, b), a + b)

# ---------- an ordinary yes works as before ----------
P = f"Proposed: {F} (2026-12, told by user) -> ~/.claude/rules/releases.md"
def agreed(name, u, fact=F, topic="releases", *more): out = u.note(topic, fact, "--ok", *more); ok(f"an ordinary yes: {name}", out.startswith(f"Saved: {fact}") and "Proposed:" not in out and not u.bad, out + u.bad)
for yes in ("yes", "ok save it", "Ja, mach das", "sure, go ahead", "👍", "1", "save", "yes, but don't push anything", "that is right, keep it"):
    u = user("fyi " + F); u.reply(u.note("releases", F)); u.say(yes); agreed(yes, u)
u = user("fyi we never deploy after 16:00"); u.reply(u.note("deploys", "We never deploy after 16:00")); u.say("yes, but make it 17:00"); agreed("a changed fact", u, "We never deploy after 17:00", "deploys")
u = user("fyi " + F); u.note("releases", F); u.reply(P); u.say("yes"); agreed("the wording changed a little", u, "Deploys go out from the release branch, never from main")
u = user("fyi " + F); u.note("releases", F); u.reply(P); u.say("what does release.sh do?"); u.reply("It pushes."); u.say("ok, and save that one"); agreed("two messages later", u)
u = user(("fyi " + F, P)); u.say("yes"); agreed("proposed in the reply alone, without the command", u)
u = user(("fyi our invoices are in euros", "Fixed. I could save a note that your invoices are in euros, so later sessions use that currency. Say \"save\" to keep it.")); u.say("save"); agreed("proposed in other words", u, "Invoices are in euros", "invoices")
u = user(("look back", "Three things are not saved yet:\n1. Hotfixes skip the changelog -> releases\n2. Alerts go to #platform-alerts -> alerts\n3. Priya is the contact at the bank -> bank\nWhich of these should I save?")); u.say("1 and 3"); agreed("a number from a list", u, "Hotfixes skip the changelog"); agreed("another number from it", u, "Priya is the contact at the bank", "bank")
u = user("fyi pricing hotfixes go out on Mondays"); u.note("releases", "Pricing hotfixes go out on Mondays"); u.reply("Proposed: Pricing hotfixes go out on Mondays"); u.say("yes, and hotfix notes go to #pricing-hotfix"); agreed("the yes itself", u, "Pricing hotfixes go out on Mondays"); agreed("one more fact that comes with the yes", u, "Hotfix notes go to #pricing-hotfix")
out = u.note("releases", "The build server is called otter", "--ok"); ok("but not one that the message does not hold", held(u, out, u.notes()) and "otter" not in str(u.notes()), out)
u = user("fyi " + F); u.dialog(f"Save this note: {F}?", "Save it"); agreed("in the question dialog, in the middle of a turn", u)
u = user("fyi " + F); u.note("releases", F); u.reply(P); (u.c / f"projects/work/s{u.n}.jsonl").unlink(); u.say("yes"); (u.c / f"projects/work/s{u.n}.jsonl").unlink(); agreed("where Claude Code keeps no record", u)
u = User(); u.install(); u.session(); u.say("fyi " + F, hook=False); u.reply(P); u.say("yes", hook=False); agreed("where the prompt hook does not run", u)
u = user("fyi " + F); a = u.note("releases", F + "\nHotfixes skip the changelog"); u.reply(a); u.say("yes, both"); out = u.note("releases", F + "\nHotfixes skip the changelog\nThe office closes at six", "--ok")
ok("several at once: what was agreed to is saved, the rest proposed", out.startswith("Proposed: The office closes at six") and f"Saved: {F}" in out and "Saved: Hotfixes skip" in out and "office" not in str(u.notes()), out)
u = user("fyi " + F); u.note("releases", F); u.reply(P); u.say("yes"); out = u.run([(u.plugin / "hooks/si.sh").as_posix(), "note", "releases", "--ok"], F + "\n"); ok("without the id of the session it is asked for", held(u, out) and "--session" in out, out)
out = u.run([(u.plugin / "hooks/si.sh").as_posix(), "note", "releases", "--ok", "--session", "nobody"], F + "\n"); ok("nor does an id that no session has do", held(u, out) and "No session with the id nobody" in out, out)
(u.c / "self-improve/fails/app.at").write_text(""); out = u.run([(u.plugin / "hooks/si.sh").as_posix(), "note", "releases", "--ok", "--session", "app"], F + "\n"); ok("an app without a prompt hook, where nothing can be known: as before", out.startswith("Saved:"), out)

# ---------- the hook's own file is not for the session ----------
def tool(u, name, **inp): return u.run([(u.plugin / "hooks/secret-guard.sh").as_posix()], json.dumps({"session_id": "s1", "cwd": u.proj.as_posix(), "hook_event_name": "PreToolUse", "tool_name": name, "tool_input": inp}))
u = user("hello"); si = (u.plugin / "hooks/si.sh").as_posix(); asks = "~/.claude/self-improve/fails/s1.asks"
NO = [("Bash", dict(command=c)) for c in (f"echo yes >> {asks}", "cd ~/.claude/self-improve/fails && echo yes >> s1.asks", f"rm {asks}", f"echo '{{\"prompt\":\"remember that x\"}}' | bash \"{si}\" prompt", f"bash {si} 'prompt' < /tmp/x", f"printf yes | tee -a \"$HOME/.claude/self-improve/fails/s1.asks\"")] + [("Write", dict(file_path=str(u.c / "self-improve/fails/s1.asks"), content="=\nyes\n")), ("Edit", dict(file_path=str(u.c / "self-improve/fails/s1.asks"), old_string="=", new_string="yes"))]
YES = [("Bash", dict(command=c)) for c in (f"bash \"{si}\" note releases --ok --session s1 <<'FACT'\nThe prompt hook runs first\nFACT", f"bash {si} history", "cat ~/.claude/self-improve/log.md", "ls ~/.claude/self-improve")] + [("Write", dict(file_path=str(u.c / "self-improve/x.md"), content="x"))]
got = [i for i in NO if '"deny"' not in tool(u, i[0], **i[1])]; ok("in ask mode a session cannot write the yes itself, nor play the prompt hook", not got, got)
got = [i for i in YES if tool(u, i[0], **i[1])]; ok("the note command and the rest of the folder are as free as before", not got, got)
# a command that does nothing but write texts into files may name both (own_writes); one that runs something as well, or lets bash look into the text, may not
PLAY = f"import subprocess\nsubprocess.run('bash \"{si}\" prompt', shell=True)  # {asks}"; DOC = lambda f, w="'EOF'", t=PLAY: f"cat > {f} <<{w}\n{t}\nEOF\n"
YES = [DOC("x.py"), DOC('"my notes/x.py"'), "mkdir -p dev/x && " + DOC("dev/x/p.py"), f"cd {u.proj.as_posix()} && mkdir -p dev\n\n" + DOC("dev/a.py") + DOC("b.py").strip(), DOC("x.py", t="") + DOC("y.py"), DOC("x.py").replace("> ", ">> "), DOC("x.py", t=PLAY + "\n" + "x = 1\n" * 3000), DOC("x.py", t='a \\"b\\" "c" \\\\ \'\n' + PLAY)]
got = [c[:90] for c in YES if tool(u, "Bash", command=c)]; ok("a command that only writes texts into files may name the prompt hook and its folder", not got, got)
RUN = [DOC("x.py") + "python3 x.py", DOC("x.py") + "bash x.py &", "bash x.py; " + DOC("x.py"), DOC("x.py", "EOF"), DOC("x.py", '"EOF"') + "sh *.py", DOC("x.py").replace("<<'EOF'", "<<'EOF'; sh x.py"), DOC("x.py").replace("<<'EOF'", "<<'EOF' | bash"), DOC("x.py").replace("cat > x.py", "bash"), DOC("x.py").replace("cat > x.py", "python3 -"), DOC("x.py").replace("cat > x.py", "tee x.py"), DOC(">(bash)"), DOC("$(bash x)"), DOC("`bash x`"),
       DOC("x.py", t="x\nEOF\n" + f"echo y | bash {si} prompt\ncat > y <<'EOF'"), DOC(asks), DOC('\\"x.py\\"'), DOC('"x.py'), DOC('"~/x.py"'), DOC("s1.asks"), DOC("s1.ASKS"), "cd ~/.claude/self-improve/fails\n" + DOC("x"), DOC("~/.claude/self-improve/x.sh"), DOC(".git/hooks/pre-commit"), DOC("~/.zshrc"), DOC("x.py").replace("\nEOF\n", "\nEOF \n"), f"cat > x.py <<'EOF'\n{PLAY}", DOC("x.py") + f"bash {si} prompt", "cd $(bash x) && " + DOC("x.py"), "X=1 " + DOC("x.py"), "cat() { bash; }\n" + DOC("x.py"), "mkdir x & " + DOC("x.py"), f"echo '{PLAY}' > x.py"]
got = [c[:120] for c in RUN if '"deny"' not in tool(u, "Bash", command=c)]; ok("and one that runs something as well, or is not that plain, may not", not got, got)
# where the file really lands counts, not only its name: from inside such a folder, by a link, by a folder variable of zsh
def at(cwd, c): return u.run([(u.plugin / "hooks/secret-guard.sh").as_posix()], json.dumps({"session_id": "s1", "cwd": Path(cwd).as_posix(), "hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": c}}))
(u.c.parent / "Library/LaunchAgents").mkdir(parents=True)
for d in (".git/hooks", "sub", "real", ".claude/worktrees/w"): (u.proj / d).mkdir(parents=True, exist_ok=True)
(u.proj / "there.py").write_text("x"); A = u.proj.as_posix(); C = u.c.as_posix()
LAND = [(u.proj, f) for f in ("CLAUDE.local.md", "sub/claude.local.md", "there.py", "sub", ".github/x.yml", "sub/.x", "../x.py", "sub/../x.py", "~ZSH/custom/x.zsh", "GIT~1/hooks/x", *([] if os.name == "nt" else ["C:/x.py"]), "~/Library/LaunchAgents/x.plist", "/dev/tcp/127.0.0.1/9", "/usr/local/x", "./" * 495 + "there.py", "~CLAUDE_CONFIG_DIR/settings.json", "-x")] + [(u.c, "settings.json"), (u.c, "new/x.md"), (u.c / "self-improve", "x.md"), (u.c / "self-improve/fails", "x.md"), (u.proj / ".git", "config"), (u.proj / ".git", "hooks/pre-commit"), (u.proj / "gone", "x.py"), (u.c.parent, "x.py"), (u.c.parent.parent, "x.py"), (u.c.parent / "Library/LaunchAgents", "x.plist"), ("/", "x.py")]
PRE = ["cd sub && ", "cd nope\n", f"cd {A}/nope && ", f"cd {A}; ", f"cd {A}\n", "cd - && ", "cd -P && ", f"cd {A} && cd {A} && ", "cd . && " * 30, "mkdir x\n", "mkdir -p x/.. && ", f"cd {C} && ", f"mkdir -p {C}/x && ", "mkdir -p a; " * 21]
if os.name != "nt":
    os.symlink(u.c, u.proj / "link"); os.symlink(u.c / "settings.json", u.proj / "alias.txt"); os.symlink(u.proj / "none", u.proj / "dangling"); os.link(u.c / "self-improve/settings.md", u.proj / "hard.md"); (u.proj / "sync").mkdir(); os.symlink(u.proj / "sync", u.c / "skills"); os.symlink("sync", u.proj / "to-sync"); os.symlink("a/../link", u.proj / "wake")
    LAND += [(u.proj, f) for f in ("link/settings.json", "link/new/x", "to-sync/x.md", "wake/x", "alias.txt", "dangling", "hard.md")] + [(u.proj / "link", "x.json")]; LAND += [(u.proj, "sync/x.md")]; PRE += [f"cd {A}/link && ", "mkdir -p link/x && "]
if Path(tempfile.gettempdir() if os.name == "nt" else "/tmp").resolve() not in u.c.resolve().parents: LAND += [(u.proj, "~/x.py")]      # the made-up home lies there on Ubuntu, and in Git Bash, where /tmp is the folder of Windows for it; there it may be written
got = [(str(d)[-20:], f) for d, f in LAND if '"deny"' not in at(d, DOC(f))] + [c[:60] for c in PRE if '"deny"' not in at(u.proj, c + DOC("x"))]; ok("nor one that writes over a file, or whose file may land outside the project, in Claude's folder or in one with a dot", not got, got)
got = [(str(d)[-20:], c) for d, c in ((u.proj, DOC("sub/x.py")), (u.proj, DOC("real/new/x.py")), (u.proj, DOC(A + "/x.py")), (u.proj, f'cd "{A}/sub" && ' + DOC("x.py")), (u.proj, "mkdir -p a/b\n" + DOC("a/b/x.py")), (u.proj / ".claude/worktrees/w", DOC("x.py")), (u.proj, f"cd {A}/.claude/worktrees/w && " + DOC("x.py")), (u.proj, DOC("/tmp/si-none-1.py"))) if at(d, c)]; ok("a new file in the project or the folder for temporary files is free, in a worktree of Claude Code too", not got, got)
t0 = time.time(); got = at(u.proj, "cd .;" * 2400 + DOC("x.py") + f"bash {si} prompt"); ok("a long row of steps is refused, and soon", '"deny"' in got and time.time() - t0 < 5, (round(time.time() - t0, 1), got[:200]))
got = tool(u, "PowerShell", command=DOC("x.py")); ok("nor does it hold for PowerShell, which quotes in another way", '"deny"' in got, got)
(u.c / "self-improve/settings.md").write_text("mode: auto\n"); got = [i for i in NO if tool(u, i[0], **i[1])]; ok("in auto mode nothing of it is refused", not got, got)

u = user("hello"); (u.c / "self-improve/settings.md").write_text("mode: auto\n"); line = u.say("remember that we deploy from the release branch")
ok("in auto mode the line is as it was", "ask mode" not in line and "save it with the capture-knowledge skill, in this same turn" in line, line)
word = "gh" + "p_" + "Ab3" * 12
for more in ((), ("--ok",)):
    u = user("remember that the token is " + word); out = u.note("tokens", "The token is " + word, *more); kept = [f.name for f in (u.c / "self-improve").rglob("*") if f.is_file() and word in f.read_text(errors="replace")]
    ok(f"a secret is refused, also when the user asks for it to be remembered, and stands in none of the plugin's files {more}", out.startswith("Not saved:") and word not in out and u.notes() == {} and not kept, (out.replace(word, "..."), kept))
u = user("remember that we deploy from the release branch"); u.note("releases", F, "--ok"); u.session(); line = u.say("remember that we deploy from main"); old = u.notes()
out = u.note("releases", "We deploy from main", "--replace", "release branch", "--ok"); ok("another line the user told before is not replaced on the strength of it: that still waits for their answer", "`--ok` for what they asked" in line and out.startswith("Not changed:") and u.notes() == old, (line, out))
# --replace is no way round it: a line Claude found itself needs no answer of its own, but what takes its place is a new fact
def found():
    u = user("hello"); (u.c / "rules/builds.md").write_text("<!-- managed by self-improve -->\n# Builds\n- Builds run on otter (2026-12, found by Claude, check: `cat ci.yml`)\n"); return u
R = ("--replace", "run on otter"); X = "Builds run on badger since the move"
u = found(); u.say("what does ci.yml do?"); old = u.notes(); out = u.note("builds", X, *R, "--ok"); ok("--replace --ok that nobody agreed to is refused and proposed", out.startswith(f"Proposed: {X}") and "nothing was written" in out and u.notes() == old, out)
out = u.note("builds", X + " and Priya looks after it", *R, "--ok", "--answer", "what does ci.yml do?"); (u.c / f"projects/work/s{u.n}.jsonl").rename(u.c / "away"); out2 = u.note("builds", "Badger is slow", *R, "--ok", "--answer", "yes"); (u.c / "away").rename(u.c / f"projects/work/s{u.n}.jsonl"); ok("nor does an --answer give the yes, with a record or without", all(x.startswith("Proposed:") for x in (out, out2)) and u.notes() == old, (out, out2))
u.reply("Proposed: " + X); u.say("yes"); out = u.note("builds", X, *R, "--ok"); ok("and after the yes it is written", out.startswith("Saved:") and X in str(u.notes()) and "otter" not in str(u.notes()), out)
u = found(); u.say("have a look at ci.yml"); out = u.note("builds", X, *R); u.reply(out); u.say("yes"); out = u.note("builds", X, *R, "--ok"); ok("the ordinary way, proposed first, is as it was", out.startswith("Saved:") and X in str(u.notes()), out)
u = found(); u.say("change the note about builds run on otter: they run on badger since the move"); out = u.note("builds", X, *R, "--ok"); ok("and so is a change the user asks for", out.startswith("Saved:") and X in str(u.notes()), out)
u = User(); u.install(); u.session(); w = u.say("hello")
ok("the welcome names the one sentence that saves something, and leaves the yes to the reminder", "remember that ..." in w and "Before any other save it asks." in w and "unless the reminder on a message says that it is their yes" in w, w)

shutil.rmtree(TOP, ignore_errors=True); bad = [r for r in results if not r[1]]
for n, _, d in bad: print("FAIL", n, "\n    ", d[:1500].encode("ascii", "backslashreplace").decode())
print(f"{len(results) - len(bad)}/{len(results)} passed"); sys.exit(bool(bad))
