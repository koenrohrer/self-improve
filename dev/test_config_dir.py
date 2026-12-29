#!/usr/bin/env python3
"""With CLAUDE_CONFIG_DIR set the plugin works in the folder Claude Code uses (row 87). Run: python3 dev/test_config_dir.py [plugin folder]
With --powershell 5.1 or --powershell 7, on Windows only, the same for the PowerShell scripts, which work where there is no Git Bash. All keys are fake."""
import json, os, shutil, subprocess, sys, tempfile, weakref
from pathlib import Path
NT = os.name == "nt"; BASH = os.environ.get("TEST_BASH", r"C:\Program Files\Git\bin\bash.exe") if NT else "/bin/bash"
PS = sys.argv.pop(sys.argv.index("--powershell") + 1) if "--powershell" in sys.argv else ""; sys.argv = [x for x in sys.argv if x != "--powershell"]
PL = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "plugin").resolve().as_posix()
KEY = "sk-test-" + "FAKEFAKEFAKE1234FAKE"; results = []; SID = "s-conf"; HEAD = "<!-- managed by self-improve -->\n# Gateway: how we use it\n"; LINE = "- The gateway runs on port 4000 (2026-12, told by user)\n"
def ok(name, cond, detail=""):
    results.append(bool(cond))
    if not cond: print("FAIL", name, "|", str(detail)[:700], flush=True)
def rd(f): return f.read_text(encoding="utf-8", errors="replace") if f.exists() else ""
class Box:
    """A made-up home folder with a repo in it. CONF is what the variable says ({h}: the home folder), REAL the folder that means."""
    def __init__(self, conf="{h}/work", real="work", link=""):
        self.t = tempfile.mkdtemp(); weakref.finalize(self, shutil.rmtree, self.t, True); self.h = Path(self.t).resolve() / "home"; self.p = self.h / "proj"; (self.p / "sub").mkdir(parents=True); (self.h / ".claude").mkdir()
        subprocess.run(["git", "init", "-q", str(self.p)]); self.c = self.h / real; self.c.mkdir(parents=True, exist_ok=True); self.old = self.h / ".claude"
        if link: (self.h / link).symlink_to(self.c, target_is_directory=True)
        keep = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")} if NT else {"PATH": os.environ["PATH"], "LANG": "C.UTF-8"}
        self.env = {**keep, "HOME": self.h.as_posix(), "USERPROFILE": self.h.as_posix(), "TMPDIR": self.t, "CLAUDE_PLUGIN_ROOT": PL, "CLAUDE_CONFIG_DIR": conf.format(h=self.h.as_posix())}
    def run(self, script, *a, i="", env={}, cwd=None):
        return subprocess.run([BASH, f"{PL}/hooks/{script}", *a], input=i.encode(), capture_output=True, env={**self.env, **env}, cwd=cwd or self.p).stdout.decode("utf-8", "replace")
    def si(self, *a, **k): return self.run("si.sh", *a, **k)
    def call(self, tool, cwd=None, **inp): return self.run("secret-guard.sh", i=json.dumps({"session_id": SID, "cwd": (cwd or self.p).as_posix(), "tool_name": tool, "tool_input": inp}, ensure_ascii=False), env={"CLAUDE_PROJECT_DIR": self.p.as_posix()})
    def put(self, f, text): f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(text.encode()); return f
    def talk(self, *said):
        M = lambda who, x: json.dumps({"type": who, "message": {"role": who, "content": x if who == "user" else [{"type": "text", "text": x}]}}, separators=(",", ":")) + "\n"
        self.put(self.c / f"projects/-p/{SID}.jsonl", "".join(M("assistant" if n % 2 else "user", x) for n, x in enumerate(said)))
        for x in said[::2]: self.si("prompt", i=json.dumps({"session_id": SID, "cwd": self.p.as_posix(), "prompt": x}))
    def start(self): return self.si("session-start", i=json.dumps({"session_id": SID, "cwd": self.p.as_posix(), "source": "startup"}))
class PsBox(Box):
    """The same with the PowerShell scripts, started as Claude Code starts them. A command is said in PowerShell's words."""
    def si(self, *a, i="", env={}, cwd=None):
        e = tw.env_for(self.h, Path(PL), TEMP=self.t, TMP=self.t, CLAUDE_CONFIG_DIR=self.env["CLAUDE_CONFIG_DIR"], **env); cwd = cwd or self.p
        rc, out, err = tw.hook(PS, f'& "{PL}/hooks/win/si.ps1" {a[0]}', i, e, cwd) if a[0] in ("prompt", "session-start") else tw.si(PS, Path(PL), e, cwd, *a, facts=i.rstrip("\n") or None)
        if err: ok("no error: " + " ".join(a)[:60], False, (rc, err))
        return out
    def call(self, tool, cwd=None, **inp):
        if tool == "Bash": tool = "PowerShell"; inp["command"] = inp["command"].replace("$CLAUDE_CONFIG_DIR", "$env:CLAUDE_CONFIG_DIR").replace("&&", ";").replace("\\ ", "` ")
        e = tw.env_for(self.h, Path(PL), TEMP=self.t, TMP=self.t, CLAUDE_CONFIG_DIR=self.env["CLAUDE_CONFIG_DIR"], CLAUDE_PROJECT_DIR=str(self.p))
        rc, out, err = tw.hook(PS, f'& "{PL}/hooks/win/secret-guard.ps1"', {"session_id": SID, "cwd": str(cwd or self.p), "tool_name": tool, "tool_input": inp}, e, cwd or self.p)
        if err: ok("no error from the guard", False, (rc, err))
        return out
if PS: import test_windows as tw; Box = PsBox
FORMS = [("a full path", "{h}/work", "work", ""), ("a slash at the end", "{h}/work/", "work", ""), ("a blank in it", "{h}/my work", "my work", ""), ("a dot in front", "{h}/.claude-work", ".claude-work", ""),
         ("a letter with an accent", "{h}/caf\u00e9", "caf\u00e9", ""), ("no plain letter or digit in it", "{h}/\u5de5\u4f5c", "\u5de5\u4f5c", ""), ("no plain letter or digit in it, and a blank", "{h}/\u5de5 \u4f5c", "\u5de5 \u4f5c", ""), ("a relative path", "conf", "proj/conf", ""), ("a relative path with ./", "./conf", "proj/conf", ""), *([] if NT else [("a link", "{h}/link", "real", "link")])]
SUBS = "rules/x.md", "self-improve/notes/x.md", "skills/a/SKILL.md", "projects/-p/memory/x.md"
for name, conf, real, link in FORMS:
    b = Box(conf, real, link); o = b.si("note", "gateway", "--ok", i="The gateway runs on port 4000\n", cwd=b.p / "sub")
    ok(f"{name}: a note is saved there and nowhere else", (b.c / "rules/gateway.md").exists() and not list(b.old.rglob("*.md")) and "~/.claude/" not in o, o)
    for d in {b.c, b.h / link if link else b.c}:
        q = d.as_posix().replace(" ", "\\ "); bad = [f for f in SUBS if "deny" not in b.call("Write", file_path=(d / f).as_posix(), content=KEY)] + [f for f in SUBS if "deny" not in b.call("Bash", command=f"echo '{KEY}' >> {q}/{f}")]
        ok(f"{name}: a made-up key is stopped, by file and by command ({d.name})", not bad, bad)
        ok(f"{name}: also with cd in front, by the variable, and from inside ({d.name})", all("deny" in x for x in (b.call("Bash", command=f"cd {q} && echo '{KEY}' >> rules/x.md"), b.call("Bash", command=f"echo '{KEY}' >> \"$CLAUDE_CONFIG_DIR/rules/x.md\""), b.call("Bash", command=f"cd \"$CLAUDE_CONFIG_DIR\"; echo '{KEY}' >> rules/x.md"), b.call("Bash", cwd=d, command=f"echo '{KEY}' >> rules/x.md"))))
        ok(f"{name}: a clean note and a key elsewhere pass as before ({d.name})", not b.call("Write", file_path=(d / "rules/x.md").as_posix(), content="The key is in the vault") and not b.call("Write", file_path=(b.p / "src/x.md").as_posix(), content=KEY) and not b.call("Bash", command=f"echo '{KEY}' >> src/x.md"))
    ok(f"{name}: ~/.claude is watched as well", "deny" in b.call("Write", file_path=(b.old / "rules/x.md").as_posix(), content=KEY)); o = b.si("note", "gateway", "--ok", i=f"The key is {KEY}\n")
    ok(f"{name}: the note command saves no key", o.startswith("Not saved: the text looks like"), o)
    b.put(b.c / "self-improve/settings.md", "mode: ask\n"); b.talk("Hello, what is the time?", "Noon.", "No, keep all my notes as they are."); f = b.c / "rules/gateway.md"; g = [f, *([b.h / link / "rules/gateway.md"] if link else [])]
    o = b.si("note", "gateway", "--remove", "port 4000", "--ok", "--answer", "yes, do that", "--session", SID); ok(f"{name}: ask mode: a yes that was not said removes nothing", "Not changed" in o and "port 4000" in rd(f), o)
    free = [f"edit of {x}" for x in g if "deny" not in b.call("Write", file_path=x.as_posix(), content=HEAD)] + [c for c in [*("rm '%s'" % x.as_posix() for x in g), 'rm "$CLAUDE_CONFIG_DIR/rules/gateway.md"'] if "deny" not in b.call("Bash", command=c)] + ["from inside"] * ("deny" not in b.call("Bash", cwd=b.c, command="rm rules/gateway.md"))
    ok(f"{name}: ask mode: nor do an edit and a command", not free, free)
    r = b.c / f"projects/-p/{SID}.jsonl"; ok(f"{name}: ask mode: the session's record is not changed", all("deny" in x for x in (b.call("Write", file_path=r.as_posix(), content="x"), b.call("Bash", command=f"rm '{r.as_posix()}'"), b.call("Bash", command=f"echo x >> \"$CLAUDE_CONFIG_DIR/projects/-p/{SID}.jsonl\""))))
    b.talk("Please forget the note about port 4000."); o = b.si("note", "gateway", "--remove", "port 4000", "--ok", "--session", SID); ok(f"{name}: ask mode: what the user asks for is done", o.startswith("Removed"), o)
b = Box(); w = b.h / "workspace"; w.mkdir(); lint = f'API_TOKEN={KEY} ./lint -c work.yml "$SRC/rules/a.yml"'
ok("a folder named work is not named by /workspace or work.yml: a key in a command there that only uses another rules folder passes", not b.call("Bash", cwd=w, command=lint)); ok("but a variable that holds the folder is seen", "deny" in b.call("Bash", cwd=w, command=f"D='{b.c.as_posix()}'; echo '{KEY}' >> \"$D/rules/x.md\""))
b = Box(); s = "\\" if PS else "/"      # a quote that ends or begins right in front of the folder's name (row 129)
free = [c for c in (f"cd $HOME{s}{q}work{q}{s}projects && echo '{KEY}' >> p{s}memory{s}MEMORY.md" for q in "'\"") if "deny" not in b.call("Bash", command=c)] + [c for c in (f"cd $HOME{s}{q}work{q} && echo '{KEY}' >> rules{s}x.md" for q in "'\"") if "deny" not in b.call("Bash", command=c)] + [c for c in (f"cd \"$HOME\"/\"work\" && echo '{KEY}' >> rules/x.md",) if "deny" not in b.call("Bash", command=c)]
ok("a quote right in front of the folder's name hides nothing", not free, free)
bad = [c for c in (f"git checkout 'work' && API_TOKEN={KEY} ./lint rules/a.yml", f"echo '{{\"env\": \"work\"}}' > src/a.json && API_TOKEN={KEY} ./lint rules/a.yml", f"echo \"{{\\\"env\\\": \\\"work\\\"}}\" > src/a.json && API_TOKEN={KEY} ./lint rules/a.yml", f"./run --env=\"work\" && API_TOKEN={KEY} pytest src/memory/", f"cat $HOME{s}'work'{s}x.json && API_TOKEN={KEY} ./lint rules/a.yml", f"ls src{s}'work'-old && API_TOKEN={KEY} ./lint rules/a.yml") if b.call("Bash", command=c)]
ok("the word itself in quotes is not the folder, nor is a path that goes on behind it", not bad, bad)
b = Box(); other = b.h / "other"; b.si("note", "gateway", "--ok", i="The gateway runs on port 4000\n"); b.env["CLAUDE_CONFIG_DIR"] = other.as_posix(); b.si("note", "gateway", "--ok", i="The gateway runs on port 5000\n")
ok("the variable changes between sessions: each session has its own folder, saved and watched", "4000" in rd(b.c / "rules/gateway.md") and "5000" not in rd(b.c / "rules/gateway.md") and "5000" in rd(other / "rules/gateway.md") and "deny" in b.call("Write", file_path=(other / "rules/x.md").as_posix(), content=KEY))
for name, conf, files, first in (("~/.claude has a CLAUDE.md, which Claude Code does not load now", "{h}/work", {".claude/CLAUDE.md": "- mine\n"}, "@AGENTS.md\n\n- one ("), ("the folder in use has one", "{h}/work", {"work/CLAUDE.md": "- mine\n"}, "@AGENTS.md\n\n- one ("), ("the repo has one", "{h}/work", {"proj/CLAUDE.md": "- x\n"}, "- one ("),
                                 ("the repo has one with only front matter", "{h}/work", {"proj/CLAUDE.md": "---\na: b\n---\n"}, "@AGENTS.md\n\n- one ("), ("a setting in the folder in use", "{h}/work", {"work/settings.json": '{"instructionFiles": "claude-md"}'}, "- one ("), ("a setting in ~/.claude, which does not count now", "{h}/work", {".claude/settings.json": '{"instructionFiles": "claude-md"}'}, "@AGENTS.md\n\n- one ("), ("unset, ~/.claude has a CLAUDE.md", "", {".claude/CLAUDE.md": "- mine\n"}, "@AGENTS.md\n\n- one (")):
    b = Box(conf, "work" if conf else ".claude"); b.put(b.p / "AGENTS.md", "- x\n"); [b.put(b.h / f, x) for f, x in files.items()]; o = b.si("note", "repo", "--ok", i="one\n")
    ok(f"the first note of a repo with an AGENTS.md: {name}", rd(b.p / "CLAUDE.local.md").startswith(first), o + rd(b.p / "CLAUDE.local.md"))
for name, at in ("the home folder is the repo", "."), ("~/.claude is the repo", ".claude"):      # there ~/.claude/CLAUDE.md is the repo's own, and Claude Code loads it
    b = Box(); r = b.h / at; subprocess.run(["git", "init", "-q", str(r)]); b.put(r / "AGENTS.md", "- x\n"); b.put(b.old / "CLAUDE.md", "- mine\n"); o = b.si("note", "repo", "--ok", i="one\n", cwd=r)
    ok(f"the first note of a repo with an AGENTS.md: {name}", rd(r / "CLAUDE.local.md").startswith("- one ("), o + rd(r / "CLAUDE.local.md"))
if NT:      # one folder, written in another way
    import ctypes
    def short(d): x = ctypes.create_unicode_buffer(500); ctypes.windll.kernel32.GetShortPathNameW(str(d), x, 500); return x.value
    for name, form, conf in ("in capitals", lambda d: str(d).upper(), "{h}/work"), ("in capitals, variable unset", lambda d: str(d).upper(), ""), ("in its short form", short, "{h}/work"), ("in its short form, variable unset", short, ""):
        b = Box(conf, "work" if conf else ".claude"); home = form(b.h); b.put(b.p / "AGENTS.md", "- x\n"); b.put(b.old / "CLAUDE.md", "- mine\n"); o = b.si("note", "repo", "--ok", i="one\n", env={"USERPROFILE": home, "HOME": home.replace("\\", "/")}); good = home != str(b.h) and rd(b.p / "CLAUDE.local.md").startswith("@AGENTS.md\n\n- one (")
        if PS and "short" in name: print(f"     told only, a named limit: the home folder is written {name}: {'loaded as before' if good else 'AGENTS.md is no longer loaded'}")
        else: ok(f"the first note of a repo with an AGENTS.md: the home folder is written {name}", good, home + o + rd(b.p / "CLAUDE.local.md"))
if PS:
    b = Box(); b.put(b.old / "rules/gateway.md", HEAD + LINE); b.put(b.old / "self-improve/settings.md", "mode: ask\nno_save: /x\n"); o = b.start()
    ok("the settings come over, the user is told of the old notes and asked, and nothing is copied yet", rd(b.c / "self-improve/settings.md") == "mode: ask\nno_save: /x\n" and "Copy nothing before the user says yes" in o and not (b.c / "rules/gateway.md").exists(), o)
    ok("the session is told which folder counts", f"Claude Code's folder here is {b.c.as_posix()}" in o, o); ok("said once", "Copy nothing" not in b.start())
    b = Box("", ".claude"); f = b.put(b.c / "rules/gateway.md", HEAD + LINE); b.put(b.c / "self-improve/settings.md", "mode: ask\n"); b.talk("Hello, what is the time?", "Noon.", "No, keep all my notes as they are."); (b.p / "rules").mkdir()
    ok("unset, ask mode: a command that runs inside ~/.claude and names only rules/... is refused, one in a project with a rules folder is not", "deny" in b.call("Bash", cwd=b.c, command="rm rules/gateway.md") and not b.call("Bash", command="rm rules/gateway.md"))
    b = Box("", ".claude"); b.put(b.old / "self-improve/settings.md", "mode: auto\n"); o = b.start() + b.si("note", "gateway", "--ok", i="The gateway runs on port 4000\n"); ok("unset: ~/.claude as ever, without a word about it", (b.old / "rules/gateway.md").exists() and "Claude Code's folder here" not in o, o)
    print(f"{sum(results)}/{len(results)} passed"); sys.exit(0 if all(results) else 1)
# notes from before
b = Box(); two = "- The owner is Ana (2026-11, told by user)\n"; b.put(b.old / "rules/gateway.md", HEAD + LINE + two); b.put(b.old / "self-improve/notes/deploys.md", HEAD + f"- Deploys use {KEY} (2026-11, told by user)\n- Deploys go out on Tuesdays (2026-11, told by user)\n")
b.put(b.old / "self-improve/settings.md", "mode: ask\nno_save: /x\n"); b.put(b.old / "self-improve/log.md", "- 2026-11-01 new skill zebra: tried in a copy\n"); b.put(b.old / "skills/zebra/SKILL.md", "---\nname: zebra\n---\n"); b.put(b.c / "rules/gateway.md", HEAD + LINE)
was = {f: f.read_bytes() for f in b.old.rglob("*") if f.is_file()}; o = b.start()
ok("the settings come over before anything is decided", rd(b.c / "self-improve/settings.md") == "mode: ask\nno_save: /x\n", o)
ok("the user is told of the old notes and asked, and nothing is copied yet", "self-improve: 3 notes and these skills: zebra" in o and "Copy nothing before the user says yes" in o and "Ana" not in rd(b.c / "rules/gateway.md"), o)
ok("the session is told which folder counts", f"Claude Code's folder here is {b.c.as_posix()}" in o, o); ok("not again on the same day", "Copy nothing" not in b.start())
b.si("old-notes", "leave"); b.put(b.c / "self-improve/old-notes.txt", "asked 2026-01-01\n"); ok("but again after a week without an answer", "Copy nothing" in b.start())
o = b.si("old-notes", "copy"); text = rd(b.c / "rules/gateway.md"); ok("a yes copies each missing note once, with its date, and the skill", text == HEAD + LINE + two and "Tuesdays" in rd(b.c / "rules/deploys.md") and (b.c / "skills/zebra/SKILL.md").exists(), o + text)
ok("a key an older guard let in is left out and named", "Left out: 1" in o and not any(KEY in f.read_text(errors="replace") for f in b.c.rglob("*") if f.is_file()), o)
ok("the old folder is as it was", {f: f.read_bytes() for f in b.old.rglob("*") if f.is_file()} == was)
b.put(b.c / "self-improve/settings.md", "mode: auto\n"); o = b.si("undo"); ok("undo takes the copies out again", o.count("Undone: no longer saved") == 2 and rd(b.c / "rules/gateway.md") == HEAD + LINE, o)
b = Box(); long = "- Tags start with v (2026-11, told by user)\n  except on Fridays\n"; b.put(b.old / "rules/tags.md", HEAD + long + "- Backups run at night (2026-11, told by user)\n  except on Fridays\n"); o = b.si("old-notes", "copy"); again = b.si("old-notes")
ok("a note that goes on in a second line is copied with it, on one line, and is not missing afterwards", rd(b.c / "rules/tags.md").endswith("- Tags start with v except on Fridays (2026-11, told by user)\n- Backups run at night except on Fridays (2026-11, told by user)\n") and "No note lies in" in again, o + again)
b = Box(); b.put(b.old / "rules/gw.md", HEAD + f"- Kept in 1Password: (2026-11, told by user)\n  Password for the db is {'Xk29vLq81z' + 'Pw77'}\n- Tags start with v (2026-11, told by user)\n"); o = b.si("old-notes", "copy"); text = rd(b.c / "rules/gw.md")
ok("a secret in the second line keeps an old note out also when the check lets it through on one line", "Left out: 1" in o and "Xk29vLq" not in o + text and "Tags start with v" in text, o + text)
b = Box(); b.put(b.old / "rules/vault.md", HEAD + f"- The gateway password is (2026-11, told by user)\n  {KEY}\n- Tags start with v (2026-11, told by user)\n"); o = b.si("old-notes", "copy"); text = rd(b.c / "rules/vault.md")
ok("a key in the second line of an old note keeps all of that note out, and it is told", "Left out: 1" in o and KEY not in o + text and "gateway password" not in text and "Tags start with v" in text, o + text)
b = Box(); b.put(b.old / "self-improve/log.md", "- 2026-11-01 new skill zebra: tried\n- 2026-11-02 new skill yak: tried\n"); [b.put(b.old / f"skills/{s}/SKILL.md", f"---\nname: {s}\n---\n") for s in ("zebra", "yak")]; b.put(b.old / "skills/yak/bin/go", f"#!/bin/sh\nexport API_KEY={KEY}\n"); o = b.si("old-notes", "copy")
ok("an old skill with a key in one of its files is not copied, the place is told and not the key, and the question stays open", "Not copied: the skill yak" in o and "skills/yak/bin/go:2" in o and KEY not in o and "skills: 1." in o and (b.c / "skills/zebra/SKILL.md").exists() and not (b.c / "skills/yak").exists() and "copied" not in rd(b.c / "self-improve/old-notes.txt"), o)
b = Box(); shutil.copytree(PL, b.h / "plugin"); g = b.h / "plugin/hooks/secret-guard.sh"; g.rename(g.with_name("real.sh")); b.put(g, 'case "$1" in --scan) if [ -e "$CLAUDE_CONFIG_DIR/self-improve/note.lock" ]; then echo locked; else echo free; fi >> "$HOME/seen" ;; esac\nexec bash "${0%/*}/real.sh" "$@"\n')
b.put(b.old / "self-improve/log.md", "- 2026-11-01 new skill zebra: tried\n"); b.put(b.old / "skills/zebra/SKILL.md", "---\nname: zebra\n---\n"); was, PL = PL, (b.h / "plugin").as_posix(); b.env["CLAUDE_PLUGIN_ROOT"] = PL; o = b.si("old-notes", "copy"); PL = was
ok("an old skill is looked at before the notes are locked", rd(b.h / "seen") == "free\n" and (b.c / "skills/zebra/SKILL.md").exists(), o + rd(b.h / "seen"))
b = Box(); b.put(b.old / "rules/gateway.md", HEAD + LINE); b.put(b.c / "rules", "a file in the way\n"); o = b.si("old-notes", "copy"); ok("a file that could not be copied is said, and the question stays open", "Not copied: " in o and "Copied: 0" in o and "copied" not in rd(b.c / "self-improve/old-notes.txt"), o + rd(b.c / "self-improve/old-notes.txt"))
b = Box(); b.put(b.old / "rules/gateway.md", HEAD + LINE); b.start(); b.si("old-notes", "leave"); ok("after a no nobody asks again and nothing is copied", "Copy nothing" not in b.start() and not (b.c / "rules/gateway.md").exists())
for name, conf in ("unset", ""), ("naming ~/.claude", "{h}/.claude"):
    b = Box(conf, ".claude"); b.put(b.old / "self-improve/settings.md", "mode: auto\n"); o = b.start() + b.si("note", "gateway", "--ok", i="The gateway runs on port 4000\n"); ok(f"{name}: ~/.claude as ever, without a word about it", (b.old / "rules/gateway.md").exists() and "CLAUDE_CONFIG_DIR" not in o and "-> ~/.claude/rules/gateway.md" in o, o)
if not NT:      # not there on Windows
    b = Box(); b.put(b.h / ".codex/x", ""); b.si("note", "gateway", "--ok", i="The gateway runs on port 4000\n"); o = b.si("agents", "on", "codex"); f = b.c / "self-improve/agent-notes.sh"
    o += subprocess.run([BASH, f.as_posix(), "codex"], input=b'{"source":"startup"}', capture_output=True, env={**b.env, "CLAUDE_CONFIG_DIR": ""}, cwd=b.p).stdout.decode() if f.exists() else ""; ok("another app gets the notes of that folder, although it does not know the variable", "port 4000" in o, o)
# a new skill: tried in a copy whose home has a .claude, kept where Claude Code looks
for form in "~/.claude", "~/work":
    b = Box(); b.put(b.p / "a.txt", "a\n"); subprocess.run(["git", "-C", str(b.p), "add", "."]); subprocess.run(["git", "-C", str(b.p), "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "one"]); cmd = f"bash {form}/skills/tidy/go.sh"
    d = b.c / "self-improve/drafts/tidy"; b.put(d / "SKILL.md", f"---\nname: tidy\ndescription: Tidies it. Use when the user asks to tidy.\n---\n\n# Tidy\n\nInputs: none\n\n1. Tidy it: `{cmd}`\n"); b.put(d / "go.sh", "echo tidy >> a.txt\n")
    o = b.si("try-skill", "tidy", "--session", SID); k = b.c / "skills/tidy/SKILL.md"; ok(f"a skill that names its folder {form} is kept there and finds its own file", k.exists() and "bash ~/work/skills/tidy/go.sh" in rd(k) and "-> ~/work/skills/tidy/SKILL.md" in o and not (b.old / "skills/tidy").exists(), o + (rd(k) if k.exists() else ""))
print(f"{sum(results)}/{len(results)} passed"); sys.exit(0 if all(results) else 1)
