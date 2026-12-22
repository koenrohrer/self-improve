# Script checks for the told cue of the prompt hook (experiment 134's variant: experiment 133's with the sentence on found lines). Run: python3 E134-checks.py <plugin folder> [<released plugin folder>]
import sys, os, json, subprocess, tempfile, hashlib, time
from pathlib import Path
PLUGIN = Path(sys.argv[1]); SI = PLUGIN / "hooks" / "si.sh"
OLD = Path(sys.argv[2]) / "hooks" / "si.sh" if len(sys.argv) > 2 else None
HEAD = "<!-- managed by self-improve -->\n"
res = []
def ok(name, cond, detail=""):
    res.append(bool(cond)); print(("ok   " if cond else "FAIL ") + name + ("" if cond else "  << " + str(detail)[:500]))
class PB:
    def __init__(self, git=True):
        self.root = Path(tempfile.mkdtemp(prefix="cue-")); self.home = self.root / "home"; self.proj = self.root / "proj"
        self.home.mkdir(); self.proj.mkdir(); self.c = self.home / ".claude"; (self.c / "rules").mkdir(parents=True)
        if git: subprocess.run(["git", "init", "-q", "."], cwd=self.proj, check=True)
    def note(self, rel, *lines, head=HEAD):
        p = self.c / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(head + "# T\n" + "\n".join(lines) + "\n"); return p
    def env(self): return {"HOME": str(self.home), "PATH": os.environ["PATH"], "CLAUDE_PLUGIN_ROOT": str(PLUGIN), "SELF_IMPROVE_TODAY": "2027-12-10"}
    def prompt(self, text, sid="s1", cwd=None, si=None):
        d = {"session_id": sid, "cwd": str(cwd or self.proj), "prompt": text}
        return subprocess.run(["/bin/bash", str(si or SI), "prompt"], input=json.dumps(d), capture_output=True, text=True, env=self.env()).stdout
    def cmd(self, *a): return subprocess.run(["/bin/bash", str(SI), *a], capture_output=True, text=True, env=self.env(), cwd=self.proj)
    def sums(self):
        h = hashlib.sha256()
        for f in sorted((self.c / "rules").rglob("*")):
            if f.is_file(): h.update(str(f).encode()); h.update(f.read_bytes())
        if (self.proj / "CLAUDE.local.md").exists(): h.update((self.proj / "CLAUDE.local.md").read_bytes())
        return h.hexdigest()
def U(s): return f"- {s} (2027-05, told by user)"
CUE = "This request touches a line the user told you"

b = PB(); b.note("rules/team.md", U("Stand-up is at 09:30 in the platform huddle"), U("Budget increases are approved by Sam"))
before = b.sums(); o = b.prompt("write a short page for a new joiner: when stand-up is and where the huddle happens")
ok("cue: a request that shares two words with a told line is told so, with the line quoted", CUE + ' ("Stand-up is at 09:30 in the platform huddle")' in o, o)
ok("cue: it names the command with the plugin's own path, and says what to do with a difference", f'run `bash "{PLUGIN}/hooks/si.sh" told` in the repo' in o and "say in your reply what the note says and what the repo says, and ask which holds; leave that line as it is until they answer." in o and "This is about told lines only: a line you found yourself that no longer holds is corrected as usual." in o and "If the user's own message gives the new value, that is their word: update the note as usual." in o, o)
ok("cue: the hook's answer is still one line", o.count("\n") == 1 and o.startswith("self-improve:"), o)
ok("cue: no notes file is changed; a marker for the session and the word cache are all that is written", before == b.sums() and (b.c / "self-improve/sessions/s1.told").exists() and (b.c / "self-improve/told.cache").exists(), list((b.c / "self-improve").rglob("*")))
o2 = b.prompt("and who approves budget increases for a team?")
ok("cue: once a session, also when a later request touches another told line", CUE not in o2, o2)
o3 = b.prompt("who approves budget increases for a team?", sid="s2")
ok("cue: another session gets it for its own first such request", CUE + ' ("Budget increases are approved by Sam")' in o3, o3)

b = PB(); b.note("rules/team.md", U("Stand-up is at 09:30 in the platform huddle")); o = b.prompt("fix the typo on the stand-up slide")
ok("cue: one shared word is not enough", CUE not in o and not (b.c / "self-improve/sessions/s1.told").exists(), o)
b = PB(); b.note("rules/team.md", "- Stand-up is at 09:30 in the platform huddle (2027-05, found by Claude, check: `true`)"); o = b.prompt("when is stand-up and where is the huddle?")
ok("cue: a line found by Claude does not set it off", CUE not in o, o)
b = PB(); (b.c / "rules/mine.md").write_text("# mine\n" + U("Stand-up is at 09:30 in the platform huddle") + "\n"); o = b.prompt("when is stand-up and where is the huddle?")
ok("cue: a file in the rules folder that the plugin does not manage is not read", CUE not in o, o)
b = PB(); b.note("rules/team.md", U("Stand-up is at 09:30 in the platform huddle")); b.cmd("pause", "s1"); o = b.prompt("when is stand-up and where is the huddle?")
ok("cue: not while saving is paused for the session", CUE not in o and "paused" in o, o)
b = PB(); b.note("rules/team.md", U("Stand-up is at 09:30 in the platform huddle")); b.cmd("repo-off", str(b.proj)); o = b.prompt("when is stand-up and where is the huddle?")
ok("cue: not in a repo where saving is switched off", CUE not in o, o)
b = PB(); b.note("rules/team.md", U("My notes on stand-up say 09:30 in the huddle"))
for t in ("check my notes on stand-up and the huddle", "/self-improve:notes-cleanup stand-up huddle"):
    o = b.prompt(t, sid="d" + str(len(t)))
    ok(f"cue: not on a request addressed to the plugin ({t[:24]})", CUE not in o, o)

b = PB(); (b.proj / "CLAUDE.local.md").write_text(U("Deploys to prod happen on Wednesday morning") + "\n"); (b.proj / "a/b").mkdir(parents=True)
for i in range(6): b.note(f"rules/t{i}.md", *[U(f"Thing {i}-{j} about widget{j} uses gadget{i} on Friday") for j in range(25)])
o = b.prompt("schedule the prod deploys for next week", cwd=b.proj / "a/b")
ok("cue: a told line in the repo's own notes is found from a subfolder, and before 150 lines of other topics", CUE + ' ("Deploys to prod happen on Wednesday morning")' in o, o[-400:])
(b.proj / "CLAUDE.local.md").write_text(U("Deploys to prod happen on Friday") + "\n"); o = b.prompt("schedule the prod deploys for next week", sid="s9")
ok("cue: the word cache follows a note that changed", '("Deploys to prod happen on Friday")' in o, o[-300:])
(b.proj / "CLAUDE.local.md").unlink(); o = b.prompt("schedule the prod deploys for next week", sid="s10")
ok("cue: and a notes file that is gone", CUE not in o, o[-300:])
b = PB(git=False); (b.proj / "CLAUDE.local.md").write_text(U("Deploys to prod happen on Wednesday morning") + "\n"); o = b.prompt("schedule the prod deploys for next week")
ok("cue: works in a folder that is not a git repository", CUE in o, o)

b = PB(); b.note("rules/team.md", U("Releases are cut on Thursday"), U("Release notes are cut from the changelog on Thursday at noon"), U("Budget increases are approved by Sam"))
o = b.prompt("when on Thursday is the release cut, and are the notes cut from the changelog?")
ok("cue: the line that shares most words is the one quoted, and the others are counted", '("Release notes are cut from the changelog on Thursday at noon", and 1 more of their lines)' in o, o)
b = PB(); b.note("rules/team.md", U('Say "ship it" in `#deploys` before $HOME/bin/deploy \\ runs, 100% of the time'))
o = b.prompt("what do I say in the deploys channel before the deploy runs?")
ok("cue: quotes, backticks, a dollar sign and a backslash in the line are passed on as they are", '`#deploys` before $HOME/bin/deploy \\ runs, 100% of the time' in o and o.count("\n") == 1, o)
b = PB(); b.note("rules/team.md", U("Stand-up is at 09:30 in the platform huddle")); d = {"cwd": str(b.proj), "prompt": "when is stand-up and where is the huddle?"}
o = subprocess.run(["/bin/bash", str(SI), "prompt"], input=json.dumps(d), capture_output=True, text=True, env=b.env()).stdout
ok("cue: without a session id nothing is said (it could not be said only once)", CUE not in o, o)

if OLD:
    PROMPTS = ["fix the failing test in parser.py", "what does this function do?", "FYI the deploy window is Tuesday", "run the release procedure again", "no, use pnpm not npm", "remember that we tag releases vX.Y", "undo that", "thanks"]
    b = PB(); b.note("rules/team.md", "- Deploys go through make ship (2027-05, found by Claude, check: `true`)"); same = []
    for i, t in enumerate(PROMPTS):
        same.append(b.prompt(t, sid=f"a{i}") == b.prompt(t, sid=f"b{i}", si=OLD).replace(str(OLD.parent.parent), str(PLUGIN)))
    ok("cue: with no told line in the notes, the hook's answer to eight kinds of request is the released hook's, byte for byte", all(same), same)
    b = PB(); b.note("rules/team.md", U("Stand-up is at 09:30 in the platform huddle")); same = []
    for i, t in enumerate(PROMPTS):
        same.append(b.prompt(t, sid=f"a{i}") == b.prompt(t, sid=f"b{i}", si=OLD).replace(str(OLD.parent.parent), str(PLUGIN)))
    ok("cue: with a told line that the request does not touch, likewise", all(same), same)
    b = PB(); b.note("rules/team.md", U("Stand-up is at 09:30 in the platform huddle")); t = "when is stand-up and where is the huddle?"
    new, old = b.prompt(t, sid="a"), b.prompt(t, sid="b", si=OLD).replace(str(OLD.parent.parent), str(PLUGIN))
    ok("cue: when it fires, the rest of the hook's answer is the released one with the cue added at its end", new.startswith(old.rstrip("\n")) and new[len(old.rstrip("\n")):].startswith(" " + CUE), (old, new))
b = PB()
for i in range(5): b.note(f"rules/t{i}.md", *[U(f"Thing {i}-{j} about widget{j} uses gadget{i} on Friday") for j in range(24)])
b.prompt("what does this function do in the parser module?", sid="warm"); t0 = time.time()
for i in range(10): b.prompt("what does this function do in the parser module?", sid=f"x{i}")
dt = (time.time() - t0) / 10
ok("cue: with 120 told lines a request that touches none takes under 80 ms (the words are read from the cache)", dt < 0.08, dt)
ok("cue: the cache holds words and lines, the list of files first", (b.c / "self-improve/told.cache").read_text().splitlines()[0].endswith("t4.md|") and "thing widget0 gadget0 friday|Thing 0-0 about widget0 uses gadget0 on Friday" in (b.c / "self-improve/told.cache").read_text(), (b.c / "self-improve/told.cache").read_text()[:300])
print(f"{sum(res)}/{len(res)} passed"); sys.exit(0 if all(res) else 1)
