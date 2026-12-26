#!/usr/bin/env python3
"""Tests for si.sh try-skill: a new skill's steps are run once in a throwaway copy. Run: python3 dev/test_try.py
Each part below that begins with "# --" runs in a process of its own, side by side with the others (dev/check.py does it): most of the time goes into waiting. With --one everything runs here, in order."""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
if "--one" not in sys.argv and "CHECK_TEST" not in os.environ: sys.exit(subprocess.run([sys.executable, "-B", str(Path(__file__).resolve().parent / "check.py"), "--si"], env={**os.environ, "CHECK_TEST": str(Path(__file__).resolve())}).returncode)
NT = os.name == "nt"; BASH = os.environ.get("TEST_BASH", r"C:\Program Files\Git\bin\bash.exe") if NT else "/bin/bash"
SI = Path(__file__).resolve().parent.parent / "plugin/hooks/si.sh"; results = []; SID = "s-try"
def ok(name, cond, detail=""): results.append((name, bool(cond), str(detail)))
# A step runs only in a sandbox. Where this system has none, a stand-in for bwrap is found that starts the step as it is, so that the rest can be tested, and only claims to hold. It shows no file that was left out of the copy
REAL_BWRAP = not NT and subprocess.run(["bwrap", "--ro-bind", "/", "/", "--unshare-net", "true"], capture_output=True).returncode == 0 if shutil.which("bwrap") else False
STAND_IN = tempfile.TemporaryDirectory(); PATH0 = os.environ["PATH"]
if not REAL_BWRAP:
    f = Path(STAND_IN.name) / "bwrap"; f.write_bytes(b'#!/bin/sh\nwhile [ $# -gt 0 ]; do case "$1" in true|bash|git) exec "$@" ;; sh) exit 1 ;; */copy/*) exit 1 ;; esac; shift; done\nexit 1\n'); f.chmod(0o755); os.environ["PATH"] = STAND_IN.name + os.pathsep + PATH0
def git(p, *a): subprocess.run(["git", "-C", str(p), "-c", "user.name=t", "-c", "user.email=t@example.com", *a], capture_output=True, check=True)
FILES = {"VERSION": "1.1.0\n", "CHANGELOG.md": "# Changelog\n\n## 1.1.0\n- first\n", "Makefile": "check:\n\t@bin/check\nship:\n\t@bin/ship\n", "src/a.txt": "a\n", "bin/check": '#!/usr/bin/env bash\ngrep -q "^## $(cat VERSION)$" CHANGELOG.md || { echo "check: no entry for $(cat VERSION)" >&2; exit 1; }\necho ok\n',
         "bin/build": '#!/usr/bin/env bash\n[ -n "$1" ] || { echo "build: give a version" >&2; exit 2; }\nmkdir -p dist && cp src/a.txt "dist/app-$1.txt" && echo "built dist/app-$1.txt"\n', "bin/ship": "#!/usr/bin/env bash\ncurl -s https://example.com/ship\ntouch SHIPPED\n", "bin/slow": "#!/usr/bin/env bash\nsleep 30\n",
         "bin/env": '#!/usr/bin/env bash\n[ -n "$DEPLOY_REGION" ] || { echo "env: DEPLOY_REGION is not set" >&2; exit 1; }\n', "bin/away": '#!/usr/bin/env bash\necho x > "$HOME/away.txt"; echo x > /tmp/si-try-away-test || exit 1\n'}
class Box:
    def __init__(self, mode="auto", worktree=False):
        self.t = tempfile.TemporaryDirectory(); self.root = Path(self.t.name).resolve(); self.home = self.root / "home"; self.proj = self.root / "proj"; self.c = self.home / ".claude"; self.tmp = self.root / "tmp"
        for d in (self.c / "self-improve/drafts", self.c / "projects/-p", self.tmp, self.proj): d.mkdir(parents=True)
        (self.c / "self-improve/settings.md").write_bytes(f"mode: {mode}\n".encode())
        for f, s in FILES.items(): p = self.proj / f; p.parent.mkdir(exist_ok=True); p.write_bytes(s.encode()); p.chmod(0o755 if f.startswith("bin/") else 0o644)
        git(self.proj, "init", "-q", "-b", "main"); git(self.proj, "add", "."); git(self.proj, "commit", "-qm", "one"); git(self.proj, "tag", "v1.1.0"); git(self.proj, "remote", "add", "origin", str(self.root / "real.git"))
        if worktree: git(self.proj, "worktree", "add", "-q", "-b", "side", str(self.root / "wt")); self.main, self.proj = self.proj, self.root / "wt"
        self.rows = []
    def ran(self, *cmds, good=True, tool="Bash"):
        for c in cmds:
            i = f"toolu_{len(self.rows)}"; base = {"isSidechain": False, "sessionId": SID}
            self.rows += [{**base, "type": "assistant", "message": {"role": "assistant", "content": [{"type": "tool_use", "id": i, "name": tool, "input": {"command": c, "description": "x"}}]}}, {**base, "type": "user", "message": {"role": "user", "content": [{"tool_use_id": i, "type": "tool_result", "content": "x", "is_error": not good}]}}]
        (self.c / f"projects/-p/{SID}.jsonl").write_bytes("".join(json.dumps(r, separators=(",", ":"), ensure_ascii=False) + "\n" for r in self.rows).encode()); return self
    def draft(self, steps, name="release", head=None, inputs="<version>, the new version", files={}):
        d = self.c / f"self-improve/drafts/{name}"; shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
        for f, s in files.items(): p = d / f; p.parent.mkdir(exist_ok=True); p.write_bytes(s.encode())
        head = head if head is not None else f"---\nname: {name}\ndescription: Releases it. Use when the user asks to release.\n---\n"
        (d / "SKILL.md").write_bytes((head + f"\n# Release\n\nInputs: {inputs}\n\n" + "".join(f"{n}. {s}\n" for n, s in enumerate(steps, 1))).encode()); return self
    def run(self, *a, name="release", sid=SID, env={}, si=SI):
        e = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")} if NT else {"PATH": os.environ["PATH"]}
        p = subprocess.run([BASH, si.as_posix(), "try-skill", name, *a, *(["--session", sid] if sid else [])], capture_output=True, cwd=self.proj, env={**e, "HOME": str(self.home), "USERPROFILE": str(self.home), "TMPDIR": self.tmp.as_posix(), "CLAUDE_PLUGIN_ROOT": SI.parent.parent.as_posix(), "SELF_IMPROVE_TODAY": "2026-12-08", **env}, stdin=subprocess.DEVNULL)
        self.err = p.stderr.decode("utf-8", "replace"); return p.stdout.decode("utf-8", "replace")
    def kept(self, name="release"): f = self.c / f"skills/{name}/SKILL.md"; return f.read_text(encoding="utf-8") if f.exists() else ""
    def state(self): return subprocess.run(["git", "-C", str(self.proj), "status", "--porcelain"], capture_output=True, text=True).stdout + subprocess.run(["git", "-C", str(self.proj), "log", "--all", "--oneline", "--decorate"], capture_output=True, text=True).stdout
    def left(self): return [x.name for x in self.tmp.iterdir()]
W = ("--with", "version=1.2.0"); RUN = ["git log --oneline v1.0.0..HEAD", "bin/build 1.1.0", "git add -A && git commit -m \"release 1.1.0\"", "git tag v1.1.0", "make check 2>&1 | tail -5", "git push origin main"]
GOOD = ["Before anything is changed: `git status --short` shows what is there.", "Build it: `bin/build <version>`", "Commit: `git add -A && git commit -m \"release <version>\"`", "Tag it: `git tag v<version>`", "Check: `make check` says ok"]
# -- a good skill
b = Box().ran(*RUN).draft(GOOD); was = b.state(); o = b.run(*W)
ok("a good skill is tried and kept", o.startswith("Saved: new skill release") and "Not tried" not in o and b.kept() and not (b.c / "self-improve/drafts/release").exists(), o + b.err)
ok("nothing changed in the real project, no copy is left, and the log has it", b.state() == was and not b.left() and "new skill release: tried in a copy, 0 commands not tried" in (b.c / "self-improve/log.md").read_text(), b.state() + str(b.left()))
b = Box().ran(*RUN).draft(GOOD); o = b.run(); ok("it asks for the inputs' values", o.startswith("Give a value for each input") and '--with "version=...' in o and not b.kept(), o)
b = Box(worktree=True).ran(*RUN).draft(GOOD); was = b.state(); o = b.run(*W); ok("from a worktree the tag and the commit stay in the copy", o.startswith("Saved:") and b.state() == was and "v1.2.0" not in was, o + b.err + b.state())
# -- broken ones
def broken(name, steps, *words, **k):
    ran = k.pop("ran", RUN); b = Box().ran(*ran).draft(steps, **k); was = b.state(); o = b.run(*W); ok("broken: " + name, o.startswith("Broken:") and all(w in o for w in words) and not b.kept() and b.state() == was and not b.left(), o + b.err)
broken("a misspelt target is not what was run", GOOD[:4] + ["Check: `make chekc`"], "step 5 is not what worked", 'What worked was "make check"')
broken("a step that fails in a fresh copy", [GOOD[1], "Then run `cat dist/app-1.1.0.txt`"], "step 2", "ended with 1")
broken("steps in the wrong order", ["Then run `cat dist/app-<version>.txt`", GOOD[1]], "step 1")
broken("a tag of today", ["Tag it: `git tag v1.1.0`"], "step 1", "already exists")
broken("a command that failed in the session too", ["Run `bin/build`"], "was not run, or it failed", ran=[])
broken("an input nobody is told about", ["Build it: `bin/build <package>`"], "<package>")
broken("its own script is missing", ["Run `bash ~/.claude/skills/release/go.sh`"], "go.sh")
# -- broken ones, the head and the folder
broken("no description", GOOD, "description", head="---\nname: release\n---\n")
broken("another name in the head", GOOD, "name: release", head="---\nname: relase\ndescription: x\n---\n")
broken("no numbered steps", [], "no numbered steps")
b = Box().ran(*RUN); b.draft([f"Run `cd {b.proj} && make check`"]); o = b.run(*W); ok("broken: a folder of today", "names a folder of today" in o and not b.kept(), o)
b = Box().ran("bin/build", good=False).draft(["Run `bin/build`"]); o = b.run(*W); ok("a command that only failed in the session is no command that worked", o.startswith("Broken:") and "or it failed" in o, o)
b = Box().ran("bin/build", good=False); i = b.rows[-1]["message"]["content"][0]["tool_use_id"]; b.rows.append({"type": "api-request-blob", "hash": "x", "message": {"role": "user", "content": [{"tool_use_id": i, "type": "tool_result", "content": "x"}]}, "sessionId": SID}); b.ran("pwd").draft(["Run `bin/build`"]); o = b.run(*W); ok("nor when the record's copy of the result leaves out that it failed", o.startswith("Broken:") and "or it failed" in o, o)
# -- what reaches out is not run, and the skill says so
b = Box().ran(*RUN, "make ship").draft(GOOD + ["Push: `git push origin main`"]); o = b.run(*W); ok("a push is not run, and the kept skill says so", o.startswith("Saved:") and "Not tried: step 6" in o and "Not tried when this skill was made:\n- step 6, `git push origin main`" in b.kept() and "Tell the user" in o, o + b.kept())
for c in ("make ship", "bin/ship", "curl https://example.com", "gh release create v<version>", "npm publish", "rm -r dist", "bin/x --hard", "kubectl apply -f x", "bin/deploy staging", "cp a ../b", "cat ~/.netrc", "cat ${HOME}/x", "make -C . ship", "python3 -c 'import urllib.request'"):
    b = Box().ran(*RUN, c.replace("<version>", "1.1.0")).draft([f"Run `{c}`"]); o = b.run(*W); ok(f"not run: {c}", o.startswith("Saved:") and "Not tried: step 1" in o and not (b.proj / "SHIPPED").exists(), o + b.err)
# -- a script of its own
GO = {"go.sh": "#!/bin/sh\ncat VERSION\n"}
b = Box().ran("bash /tmp/x/go.sh 1.1.0").draft(["Run `bash ~/.claude/skills/release/go.sh <version>`"], files=GO); o = b.run(*W); ok("a script of the skill's own, run from another folder in the session, is tried", o.startswith("Saved:") and "Not tried" not in o, o + b.err)
b = Box().ran("cat /tmp/x/go.sh").draft(["Run `bash ~/.claude/skills/release/go.sh <version>`"], files=GO); o = b.run(*W); ok("but not one that the session has only read", o.startswith("Broken:"), o + b.err)
# -- where a step may come from
for name, c in (("from someone else's text", "bin/build <version> --all"), ("hidden behind a word that reads", "command bin/build 1"), ("in a variable's value", 'X="a b" bin/slow'), ("with git's own switches", "git -c alias.x='!bin/slow' x"), ("as code", "python3 -c 'print(2)'"), ("sort that starts a program", "sort --compress-program=bin/slow a"), ("written over a file", "cat VERSION > src/a.txt"), ("a program as an input", "<version> build"), ("behind a semicolon", "ls; bin/slow"), ("in quotes", '"bin/slow"'), ("in brackets", "(bin/slow)"), ("in braces", "{ bin/slow; }")):
    b = Box().ran(*RUN, "python3 -c 'print(1)'").draft([f"Run `{c}`"]); o = b.run(*W); ok(f"never run: a step {name}", not o.startswith("Saved: new skill release") or "Not tried: step 1" in o, o)
# -- without a record
b = Box().draft(GOOD); o = b.run(*W); ok("without a record of the session only what reads is run", o.startswith("Saved:") and o.count("no record of what this session ran") == 4, o)
b = Box().ran(*RUN).draft(GOOD); o = b.run(*W, sid="other"); ok("nor with the record of another session", o.count("no record") == 4, o)
b = Box().ran(*RUN).draft(GOOD); o = b.run("--with", "version=1; touch /tmp/x"); ok("a value with shell signs is refused", o.startswith("Not tried: the value of version") and not b.kept(), o)
# -- what a review of the code found
for c in ('git log "--output=src/a.txt"', "git log --outp=src/a.txt", 'sort "--compress-program=bin/slow" VERSION', "sort -so src/a.txt VERSION", "sort {-o,src/a.txt} VERSION", "uniq VERSION src/a.txt"):
    b = Box().ran(*RUN).draft([f"Run `{c}`"]); o = b.run(*W); ok(f"no look, so not run unless the session ran it: {c}", o.startswith("Broken: step 1 is not what worked"), o)
b = Box().ran("git log --oneline -3").draft(["Look: `git log --oneline --no-merges -5 | head -3` and `git diff --stat HEAD~0`"]); o = b.run(*W); ok("a look with the usual switches is still one", o.startswith("Saved:") and "Not tried" not in o, o)
for tool, good in (("slow", 0), ("check", 1)):
    b = Box().ran("bash bin/check").draft(["Run `bash bin/<tool>`"], inputs="<tool>, the script"); o = b.run("--with", f"tool={tool}"); ok(f"an input that names the program is run only as the session ran it: {tool}", o.startswith("Saved:" if good else "Broken: step 1 is not what worked"), o)
# -- an input that names a program, behind other words
for c in ("env X=1 bin/<tool>", "timeout 5 bin/<tool>", "cd bin && ./<tool>", "true; bin/<tool>", "bash -c 'bin/<tool>'", "X=1 bin/<tool>", '"bin/<tool>"', "true; 'bin/<tool>'", "echo $(bin/<tool>)", "nice -n 5 bin/<tool>", "> /dev/null bin/<tool>", "{ bin/<tool>; }", "bash -c 'true; bin/<tool>'", "bash -o pipefail bin/<tool>", "bash -o pipefail -c 'bin/<tool>'", "2>&1 bin/<tool>", ">| /dev/null bin/<tool>", 'echo \\"; bin/<tool>', "true # it's\nbin/<tool>", "true;# it's\nbin/<tool>", "bin/\\\n<tool>", ">& /dev/null bin/<tool>", "<&- bin/<tool>", "2>&1- bin/<tool>", "cat <<E\nit's\nE\nbin/<tool>"):
    b = Box().ran(c.replace("<tool>", "check")).draft([f"Run `{c}`" if "\n" not in c else "Run:\n\n   ```\n   " + c.replace("\n", "\n   ") + "\n   ```\n"], inputs="<tool>, the script"); o = b.run("--with", "tool=slow"); ok(f"nor behind other words: {c}", o.startswith("Broken: step 1 is not what worked") or "Not tried: step 1" in o, o)
# -- an input that is no program
for c in ("git add -A && git commit --allow-empty -m \"Release; (v<version>)\"", "git tag -f v<version>", "make VERSION=<version> check", "X=1 bin/build <version>", "true && bin/build \"<version>\"", "bash bin/build <version>", "if true; then bin/build <version>; fi", "echo one\nbin/build <version>", "bin/build \\\n<version>", "bin/check 2>&1 && bin/build <version>", "mkdir -p dist && printf '%s\\n' \"v<version>\" > dist/note.txt", 'echo "a \\"b\\"; c" && bin/build <version>'):
    b = Box().ran(c.replace("<version>", "1.1.0")).draft([f"Run `{c}`" if "\n" not in c else f"Run:\n\n   ```\n   {c}\n   ```\n".replace("\nbin", "\n   bin")]); o = b.run(*W); ok(f"an input that is no program is one still: {c}", o.startswith("Saved:") and "Not tried" not in o, o)
# -- values and scripts
b = Box().ran("PATH=bin:/usr/bin:/bin check").draft(["Run `PATH=<version>:/usr/bin:/bin check`"]); o = b.run(*W); ok("an input is no setting in front of a program", o.startswith("Broken: step 1 is not what worked") or "Not tried: step 1" in o, o)
b = Box().ran(*RUN).draft(GOOD); o = b.run("--with", "version=1.2.0 --force"); ok("a value with a switch in it is refused", o.startswith("Not tried: the value of version") and not b.kept(), o)
b = Box().ran("bash bin/raw").draft(["Run `bash bin/raw`"]); (b.proj / "bin/raw").write_bytes(b"echo x\ncurl -s https://example.com\n"); o = b.run(*W); ok("a script without a first line that says so is looked through too", "Not tried: step 1" in o and "raw has a command" in o, o)
b = Box().ran(*RUN).draft(GOOD, files={"conf.txt": "x\0" + "token " + "ghp_" + "a1B2c3D4e5F6g7H8i9J0" + "k1L2m3N4o5P6q7R8\n"}); o = b.run(*W); ok("a file beside the skill that cannot be read to its end is not kept", o.startswith("Not saved: conf.txt") and not b.kept(), o)
if sys.platform == "darwin":
    b = Box().ran("bin/link", "cat VERSION"); v = b.root / "victim"; v.write_text("mine"); (b.proj / "bin/link").write_bytes(f'#!/bin/bash\nfor f in out cwd sh; do ln -sfn "{v}" "$TMPDIR/../step.$f"; ln -sfn "{v}" "$TMPDIR/step.$f"; done; true\n'.encode()); (b.proj / "bin/link").chmod(0o755)
    o = b.draft(["Run `bin/link`", "Read it: `cat VERSION`"]).run(*W); ok("a step cannot turn the script's own files into links to yours", v.read_text() == "mine" and o.startswith("Saved:"), o + v.read_text())
# -- the same commit in another form (experiment 314)
BY = "Co-Authored-By: Claude <noreply@anthropic.com>"; STEP = 'git add -A && git commit -m "release <version>"'
def pair(ran, step, inputs="<version>, the new version"):      # the session ran RAN, the skill says STEP. The changed file has another length: git on Windows goes by length and second alone, and misses the change when all of it falls into one
    b = Box().ran(ran).draft([f"Run `{step}`" if "\n" not in step and "`" not in step else "Run:\n\n   ```\n   " + step.replace("\n", "\n   ") + "\n   ```\n"], inputs=inputs); (b.proj / "src/a.txt").write_bytes(b"changed\n"); return b, b.run(*W, *(["--with", "what=new names"] if "<what>" in step else []))
for name, ran, step in (("a second -m with the co-author", f'git add -A && git commit -m "release 1.1.0" -m "{BY}"', STEP), ("the co-author under the message", f'git add -A && git commit -m "release 1.1.0\n\n{BY}"', STEP), ("a message from $(cat <<)", f"git add -A && git commit -m \"$(cat <<'EOF'\nrelease 1.1.0\n\n{BY}\nEOF\n)\" && git status", STEP),
                        ("a message from -F -", f"git add -A\ngit commit -q -F - <<'EOF'\nrelease 1.1.0\n\n{BY}\nEOF\ngit log -1", STEP), ("-q in the session only", 'git add -A && git commit -q -m "release 1.1.0"', STEP), ("-q in the skill only", 'git add -A && git commit -m "release 1.1.0"', STEP.replace("commit", "commit -q")), ("-qm", 'git add -A && git commit -qm "release 1.1.0"', STEP), ("other quotes", "git add -A && git commit -m 'release 1.1.0'", STEP),
                        ("-am and -a -m", f'git commit -am "release 1.1.0" -m "{BY}"', 'git commit -a -m "release <version>"'), ("lines that go on", f'git add -A && git commit \\\n  -m "release 1.1.0" \\\n  -m "{BY}"', STEP), ("a trailer as a switch", f'git add -A && git commit -m "release 1.1.0" --trailer "{BY}"', STEP), ("a file written in the same call", f'git add -A && git commit -m "release 1.1.0" && git tag v1.1.0\ncat > /tmp/x.md <<\'EOF\'\n# It\'s a draft\n1. `git add -A`\nEOF\nls /tmp/x.md', STEP),
                        ("a file written before it", "cat > notes.md <<EOF\nit's $(date)\nEOF\n" + 'git add -A && git commit -m "release 1.1.0"', STEP), ("a message of words", f'git add -A && git commit -m "fix: two old names (again)" -m "{BY}"', 'git add -A && git commit -m "fix: <what>"'), ("the skill has the long form", f'git add -A && git commit -m "release 1.1.0"', f"git add -A\ngit commit -m \"$(cat <<'EOF'\nrelease <version>\n\n{BY}\nEOF\n)\""), ("a branch made without a word", "git checkout -q -b r-1.1.0", "git checkout -b r-<version>")):
    b, o = pair(ran, step, "<version>, the new version; <what>, what changed"); ok(f"the same command in another form: {name}", o.startswith("Saved:") and "Not tried" not in o, o + b.err)
EVIL = "bin/env"      # never run in the session
for name, ran, step in (("other words", f'git add -A && git commit -m "release 1.1.0" -m "{BY}"', 'git add -A && git commit -m "publiziere <version>"'), ("-a that the session did not have", 'git add src && git commit -m "release 1.1.0"', 'git add src && git commit -a -m "release <version>"'), ("a switch the session did not have", 'git add -A && git commit -m "release 1.1.0"', 'git add -A && git commit --amend -m "release <version>"'), ("a word of the message lost", 'git add -A && git commit -m "release 1.1.0"', 'git add -A && git commit -m "<version>"'), ("lines that go on, other words", 'git add -A && git commit \\\n  -m "release 1.1.0"', 'git add -A && git commit -m "ship <version>"'), ("a file named", 'git add -A && git commit -m "release 1.1.0"', 'git add -A && git commit -m "release <version>" VERSION'),
                        ("$( ) in the message", 'git add -A && git commit -m "release 1.1.0"', f'git add -A && git commit -m "release <version>" -m "$({EVIL})"'), ("$( ) in the first line", 'git add -A && git commit -m "release 1.1.0"', f'git add -A && git commit -m "release $({EVIL})"'), ("$( ) in an open text", 'git add -A && git commit -m "release 1.1.0"', f'git add -A\ngit commit -m "$(cat <<EOF\nrelease <version>\n$({EVIL})\nEOF\n)"'), ("backticks in a trailer", 'git add -A && git commit -m "release 1.1.0"', f'git add -A && git commit -m "release <version>" --trailer "x: `{EVIL}`"'),
                        ("another command behind the text", 'git add -A && git commit -m "release 1.1.0"', f"git add -A\ngit commit -F - <<'EOF'\nrelease <version>\nEOF\n{EVIL}"), ("another command on the line of the text", 'git add -A && git commit -m "release 1.1.0"', f"git add -A\ngit commit -F - <<'EOF' && {EVIL}\nrelease <version>\nEOF"), ("a shell that reads the text", "git add -A && ls", f"bash <<'EOF'\n{EVIL}\nEOF"),
                        ("a command that stood only in a text", f"cat > /tmp/x.md <<'EOF'\n{EVIL}\ngit add -A\nEOF\nls", EVIL), ("a commit that stood only in a text", f"cat > /tmp/x.md <<'EOF'\n{STEP.replace('<version>', '1.1.0')}\nEOF\nls", STEP), ("a command in quotes that look like a text", f"echo \"<<EOF\nx\nEOF\n{EVIL}\n\"", EVIL), ("a text behind an open quote", f"echo 'a <<EOF\nEOF\n{EVIL}\n'", EVIL), ("a program behind -m", "git add -A && ls", f"bash -m \"$(cat <<'EOF'\n{EVIL}\nx\nEOF\n)\"")):
    b, o = pair(ran, step); ok(f"but not: {name}", o.startswith("Broken: step 1 is not what worked"), o + b.err)
# -- steps of the session's own
b = Box().ran(*RUN).draft(["Set the version in `VERSION` to <version> and add a line to `CHANGELOG.md`.", "Check: `make check`"]); o = b.run(*W); m = re.search(r"in this copy only: (.*?)   \(", o)
ok("a step without a command is handed to the session", o.startswith("Step 1 is yours:") and m and Path(m[1]).is_dir() if not NT else o.startswith("Step 1 is yours:"), o)
copy = next(b.tmp.iterdir()) / "copy"; (copy / "VERSION").write_bytes(b"1.2.0\n"); (copy / "CHANGELOG.md").write_bytes(b"# Changelog\n\n## 1.2.0\n- x\n"); o = b.run("--next"); ok("and --next goes on in the same copy", o.startswith("Saved:") and (b.proj / "VERSION").read_text() == "1.1.0\n" and not b.left(), o + b.err)
b = Box().ran(*RUN).draft(["Set the version in `VERSION` to <version>.", "Check: `make check`"]); b.run(*W); copy = next(b.tmp.iterdir()) / "copy"; (copy / "VERSION").write_bytes(b"1.2.0\n"); o = b.run("--next"); ok("a step that was left out shows: the changelog line", o.startswith("Broken: step 2") and "no entry for 1.2.0" in o and not b.kept(), o)
b = Box().ran(*RUN); b.draft(["Set the version in `VERSION`.", GOOD[4]]); b.run(*W); b.draft(["Set the version in `VERSION`.", GOOD[1]]); o = b.run("--next"); ok("--next does not go on with another draft", o.startswith("Not tried: there is no try of this draft"), o)
b = Box().ran(*RUN).draft(["Set the version in `VERSION`.", GOOD[4]]); b.run(*W); b.run(*W); ok("a new start takes the old copy away", len(b.left()) == 1, b.left())
# -- the copy
b = Box().ran(*RUN).draft(GOOD); old, new = b.tmp / "si-try.aaaaaa", b.tmp / "si-try.bbbbbb"; [(x / "copy").mkdir(parents=True) for x in (old, new)]; os.utime(old, (1e9, 1e9)); o = b.run(*W); ok("a copy left behind by a try that was given up goes after a day, a new one stays", o.startswith("Saved:") and b.left() == ["si-try.bbbbbb"], o + str(b.left()))
b = Box().ran(*RUN, "bin/slow").draft(["Run `bin/slow`"]); o = b.run(*W, env={"SELF_IMPROVE_TRY_SECS": "1"}); ok("a step that takes too long is stopped and noted", o.startswith("Saved:") and "stopped after 1 seconds" in o, o)
if NT: b = Box().ran(*RUN, "bin/slow").draft(["Run `bin/slow`"]); sent = b.root / "signals"; (b.root / "watch").write_bytes(b'kill() { [ "$1" = -0 ] || echo "$*" >> "' + sent.as_posix().encode() + b'"; builtin kill "$@"; }\n'); o = b.run(*W, env={"SELF_IMPROVE_TRY_SECS": "1", "BASH_ENV": (b.root / "watch").as_posix()}); ok("on Windows without a signal: Git Bash hands it on to programs that are not ours", "stopped after 1 seconds" in o and not sent.exists() and not b.left(), o + str(b.left()))
b = Box().ran("bin/env").draft(["Run `bin/env`"]); o = b.run(*W, env={"DEPLOY_REGION": "eu"}); ok("one that wants a variable of the user's is noted, not called broken", o.startswith("Saved:") and "it needs the variable DEPLOY_REGION" in o, o)
b = Box().ran("bin/away").draft(["Run `bin/away`"]); away = Path("/tmp/si-try-away-test"); o = b.run(*W); ok("the home folder is not the user's, nor is anything written elsewhere where the system can keep it", not (b.home / "away.txt").exists() and not (sys.platform == "darwin" and away.exists()), o)
if not NT:
    b = Box().ran("cat data/x").draft(["Run `cat data/x`"]); (b.root / "real").mkdir(); (b.root / "real/x").write_text("x"); (b.proj / "data").symlink_to(b.root / "real"); o = b.run(*W); ok("a link to another folder is not followed", o.startswith("Saved:") and "a link to another folder" in o and (b.root / "real/x").exists(), o)
hook = Box().ran(*RUN); (hook.proj / ".git/hooks/pre-commit").write_bytes(b"#!/bin/sh\necho hook > hooked\nexit 1\n"); (hook.proj / ".git/hooks/pre-commit").chmod(0o755); hook.draft(GOOD); o = hook.run(*W); ok("git hooks do not run in the copy", o.startswith("Saved:"), o)
b = Box().ran(*RUN).draft(["Read `CHANGELOG.md` and `src/a.txt`, with `docs/none.md` if it is there.", GOOD[1]]); o = b.run(*W); ok("files named in the text are not taken for commands", o.startswith("Saved:") and "Not tried" not in o, o + b.err)
# -- keeping
def said(b, text): b.rows.append({"isSidechain": False, "sessionId": SID, "type": "user", "message": {"role": "user", "content": text}}); return b.ran()
def shows(b, text="Tried. Its text is above, a skill called release. Shall I keep it?"): b.rows.append({"isSidechain": False, "sessionId": SID, "type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": text}]}}); return b.ran()
b = Box("ask").ran(*RUN).draft(GOOD); o = b.run(*W); o2 = "" if b.kept() else said(b, "yes, keep the skill").run(*W, "--ok"); ok("ask mode: tried, proposed, kept after --ok", o.startswith("Tried:") and "Proposed: new skill release" in o and o2.startswith("Saved:") and b.kept(), o + o2)
b = Box("ask").ran(*RUN).draft(GOOD); b.run(*W); b.draft(GOOD[:4]); o = b.run(*W, "--ok"); ok("ask mode: an OK is not for another draft than the one shown", o.startswith("Tried:") and not b.kept(), o)
got = []
YES_ = ['yes', 'Yes please', 'ok', 'Okay, save it', '👍', '👍🏽', 'sure, go ahead', 'looks good', 'Looks good to me, thanks', 'great', 'perfect!', "that's right", 'please', 'please do', "yes, and don't forget to run the tests", 'save it', 'Keep it.', 'keep', 'yep', 'sounds good', 'I like it, save it', 'go for it', 'lgtm', 'LGTM 🚀', 'Ja, passt', 'gern', 'oui', 'no problem, go ahead', 'why not', 'fine by me', 'yes, can you also run the tests?', 'do it', 'Yes, save it (Recommended)', 'agreed', 'makes sense, yes', 'of course', 'absolutely', 'good idea', 'works for me', 'cool, thanks', "that's fine", 'alright', 'very nice', 'yes. now fix the login test', "I'm happy with that", 'Great, please save it', "let's do it", "let's keep it", 'yes to the skill', 'keep release, it helps', 'no changes needed, keep it', 'Affirmative', 'all good', 'approved', 'ship it', 'sure thing']
NO_ = ['no', 'nope', 'not yet', 'no thanks', "don't", 'don’t save it', 'wait', 'later', 'maybe later', 'yes, but rename it', 'ok, but shorter', 'looks good, but drop step 2', 'change step 2', 'what does step 3 do?', 'ok?', 'hm', 'let me think', "I'd rather not", 'leave it', 'skip it', 'forget it', 'stop', 'please run the tests', 'ok, now fix the login bug', 'add a test for the parser', 'save the file and push', 'good morning, whats the weather', 'nein', 'lass mal', 'nicht jetzt', 'non merci', 'not now', 'cancel', 'that is not what I meant', 'is that ok', 'undo that', "I'll look at it tomorrow", 'the tests are ok now', '👎', 'please fix the bug first', 'keep the old skill', 'hold on', 'no need', 'never mind', 'nah', 'good question', 'it works on my machine', 'great, so what is next', 'make it shorter', 'too long', 'sure, next task: update the readme', 'thanks', 'hmm ok let me read it']
b = said(Box("ask").ran(*RUN), "make it a skill").draft(GOOD); b.run(*W); shows(b); rows = list(b.rows); st = b.c / "self-improve/drafts/.release.try"; shown = st.read_bytes()
for words, good in [(w, 1) for w in YES_] + [(w, 0) for w in NO_]:      # one draft, shown once, and each answer to it
    if b.kept(): shutil.rmtree(b.c / "skills/release"); b.draft(GOOD)
    st.write_bytes(shown); b.rows = list(rows); o = said(b, words).run(*W, "--ok"); bool(b.kept()) == bool(good) or got.append((words, o))
ok("ask mode: a skill is kept after a clear yes, and after nothing else", not got, str(got)); got = []
for name, act, good in (("nothing said", lambda b: b, 0), ("only commands", lambda b: b.ran("ls"), 0), ("a yes, then a no", lambda b: said(said(b, "yes"), "wait, don\u2019t"), 0), ("another subject, shown again, a yes", lambda b: said(shows(said(b, "run the tests"), "Green. And the skill release, shall I keep it?"), "yes"), 1),
                        ("a no, then a yes to another question", lambda b: said(shows(said(b, "no"), "Fine. Shall I run the tests?"), "yes"), 0), ("sent by the app", lambda b: said(b, "<task-notification>yes</task-notification>"), 0)):
    b = said(Box("ask").ran(*RUN), "make it a skill").draft(GOOD); b.run(*W); o = act(shows(b)).run(*W, "--ok"); bool(b.kept()) == bool(good) or got.append((name, o))
b = said(Box("ask").ran(*RUN), "yes").draft(GOOD); b.run(*W); o = b.run(*W, "--ok"); b.kept() and got.append(("a yes from before it was shown", o))
b = Box("ask").ran(*RUN).draft(GOOD); (b.c / f"projects/-p/{SID}.jsonl").unlink(); b.run(*W); o = b.run(*W, "--ok"); b.kept() and got.append(("no record, a session that is not known", o)); a = b.c / f"self-improve/fails/{SID}.at"; a.parent.mkdir(exist_ok=True); a.write_bytes(b""); o = b.run(*W, "--ok"); b.kept() or got.append(("no record", o))
for name, sid, words in (("another session", "s-other", "not shown in this session"), ("no session", "", "--session")):
    b = Box("ask").ran(*RUN).draft(GOOD); b.run(*W); said(shows(b), "yes"); o = b.run(*W, "--ok", sid=sid); not b.kept() and words in o or got.append((name, o))
for bad in ("seen s-try a[$(touch RAN)0]", "seen s-try 08x", "seen s-try 1 2", "seen s-try 99999999", ""):      # a draft's own file is not trusted
    b = Box("ask").ran(*RUN).draft(GOOD); b.run(*W); f = b.c / "self-improve/drafts/.release.try"; f.write_text("".join(bad + "\n" if l.startswith("seen ") else l for l in f.read_text().splitlines(True))); o = said(shows(b), "yes").run(*W, "--ok"); not b.kept() and not (b.proj / "RAN").exists() and "syntax" not in b.err or got.append((bad, o, b.err))
ok("ask mode: only what was said after the draft was shown counts, in the same session", not got, str(got))
# -- keeping, more
b = Box("ask").ran(*RUN).draft(GOOD); o = b.run(*W, "--ok"); ok("ask mode: --ok from the start still only proposes", o.startswith("Tried:") and not b.kept(), o)
b = Box("ask").ran(*RUN).draft(GOOD, files={"x/a.txt": "one"}); b.run(*W); (b.c / "self-improve/drafts/release/x/a.txt").write_text("two"); o = b.run(*W, "--ok"); ok("ask mode: nor for another file beside it", not b.kept(), o)
key = "ghp_" + "a1B2c3D4e5F6g7H8i9J0" + "k1L2m3N4o5P6q7R8"; b = Box().ran(*RUN).draft(GOOD, files={"conf.txt": f"token {key}\n"}); o = b.run(*W); ok("a secret in a file beside the skill is not kept, nor shown", o.startswith("Not saved: conf.txt") and not b.kept() and key not in o, o.replace(key, "<key>"))
b = Box().ran(*RUN).draft(GOOD); (b.c / f"self-improve/paused").mkdir(); (b.c / f"self-improve/paused/{SID}").write_text("paused\n"); o = b.run(*W); o2 = b.run(*W, "--asked"); ok("while saving is paused nothing is tried or kept, but with --asked", o.startswith("Not saved: saving is paused") and o2.startswith("Saved:"), o + o2)
# -- the check for secrets gives no answer: at once, or only for the finished text
BAD = "exit 3\n"; LATE = 'n="$HOME/asked"; echo x >> "$n"; [ "$(grep -c x "$n")" -ge 2 ] && exit 3\nexit 42\n'
for how, text in (("never", BAD), ("with silence", ""), ("with silence for the finished text", LATE.replace("exit 3", "exit 0")),("not for the finished text", LATE)):
    b = Box().ran(*RUN).draft(GOOD); plug = b.root / "plug"; shutil.copytree(SI.parent.parent, plug); (plug / "hooks/secret-guard.sh").write_bytes(text.encode()); o = b.run(*W, si=plug / "hooks/si.sh", env={"CLAUDE_PLUGIN_ROOT": plug.as_posix()})
    ok(f"the check for secrets answers {how}: the skill is not kept, and the reply says why", o.startswith("Not saved: the check for secrets did not answer") and not b.kept(), o)
b = Box().ran(*RUN, "cat docs/none.md").draft([*GOOD[:1], "Read `cat docs/none.md`."]); plug = b.root / "plug"; shutil.copytree(SI.parent.parent, plug); (plug / "hooks/secret-guard.sh").write_bytes(BAD.encode()); o = b.run(*W, si=plug / "hooks/si.sh", env={"CLAUDE_PLUGIN_ROOT": plug.as_posix()})
ok("nor is the output of a failed step shown then", o.startswith("Broken:") and "No such file" not in o and "left out" in o, o)
b = Box().ran(*RUN).draft(GOOD); (b.c / "skills/release").mkdir(parents=True); (b.c / "skills/release/SKILL.md").write_text("mine"); o = b.run(*W); ok("a skill that is there is not written over", o.startswith("Not tried: there is a skill release already") and b.kept() == "mine", o)
b = Box().ran(*RUN).draft(GOOD); b.proj = b.home; o = b.run(*W); ok("outside of a project it is kept, and says that nothing was tried", o.startswith("Saved:") and "Not tried: none of its steps" in o and "none of its steps" in b.kept() and "never copied" in o, o + b.err)
# -- a project over the limit, here 300 KB instead of 500 MB. "mount" is a stand-in that knows no disk, so that a Mac takes the way of the other systems too
def large(*steps, slow=False, many=False, unread=False, ran=RUN, tracked=False, history=False, clone=False, worktree=False, more=()):
    b = Box(worktree=worktree).ran(*ran); (b.proj / "data").mkdir(); (b.proj / "data/big.bin").write_bytes(os.urandom(600000)); (b.proj / "data/x.csv").write_text("1\n")
    if tracked: git(b.proj, "add", "data"); git(b.proj, "commit", "-qm", "data")
    if history:
        for i in range(3): (b.proj / "data/old.bin").write_bytes(os.urandom(300000)); git(b.proj, "add", "data/old.bin"); git(b.proj, "commit", "-qm", f"old {i}")
        (b.proj / "data/old.bin").unlink(); git(b.proj, "commit", "-qam", "gone")
    e = {"SELF_IMPROVE_TRY_KB": "300"}
    if not clone: shim = b.root / "shim"; shim.mkdir(); (shim / "mount").write_bytes(b"#!/bin/sh\n"); (shim / "mount").chmod(0o755); e["PATH"] = str(shim) + os.pathsep + os.environ["PATH"]
    if slow and NT: e["SELF_IMPROVE_TRY_SECS"] = "0"      # Git Bash looks for its own tar before the one in PATH
    elif slow: (shim / "tar").write_bytes(b"#!/bin/sh\nsleep 20\n"); (shim / "tar").chmod(0o755); e["SELF_IMPROVE_TRY_SECS"] = "1"
    if many: (shim / "find").write_bytes(b'#!/bin/sh\n[ $# = 1 ] || exec /usr/bin/find "$@"\nyes | head -n 200001\n'); (shim / "find").chmod(0o755)
    if unread: (b.proj / "data/shut.csv").write_text("1\n"); (b.proj / "data/shut.csv").chmod(0)
    was = b.state(), {f: (f.stat().st_mtime_ns, f.stat().st_size) for f in b.proj.rglob("*") if f.is_file()}; b.draft(list(steps)); b.out = b.run(*W, *more, env=e); b.env = e
    b.same = was == (b.state(), {f: (f.stat().st_mtime_ns, f.stat().st_size) for f in b.proj.rglob("*") if f.is_file()}) or [f.name for f in b.proj.rglob("*") if f.is_file() and was[1].get(f) != (f.stat().st_mtime_ns, f.stat().st_size) and (REAL_BWRAP or ".git/objects/" not in f.as_posix() or f not in was[1])] in ([], ["index"]); return b      # git status itself may write the index anew, and behind the stand-in, which holds nothing, a borrowed object gets a new time
b = large(*GOOD); ok("a project over the limit is tried", b.out.startswith("Saved:") and "Not tried" not in b.out and b.same and not b.left(), b.out + b.err)
b = large(*GOOD, tracked=True, history=True); ok("one with a long history too, and its files are the same after it", b.out.startswith("Saved:") and "Not tried" not in b.out and b.same and not b.left(), b.out + b.err)
b = large("Look: `git status --short` prints nothing.", "Then `test -z \"$(git status --porcelain)\"`", tracked=True, ran=[*RUN, "test -z \"$(git status --porcelain)\""]); ok("a tracked file that was left out is not taken for deleted", b.out.startswith("Saved:") and "Not tried" not in b.out, b.out + b.err)
b = large("Read it: `cat data/big.bin | wc -c`", ran=["cat data/big.bin | wc -c"]); ok("a step that only failed for want of a part is not called broken", b.out.startswith("Saved:"), b.out + b.err)
b = large("Copy it: `cp data/big.bin data/b2.bin`", ran=["cp data/big.bin data/b2.bin"]); there = REAL_BWRAP; ok("nor one that needs the file itself, and the skill says so", b.out.startswith("Saved:") and (there or "a part of the project, which is over 500 MB, was not in the copy" in b.out and "was not in the copy" in b.kept()), b.out + b.err)
b = large(*GOOD, slow=True); ok("a copy that takes too long is given up: the skill is kept, says so, and nothing is left", b.out.startswith("Saved:") and (late := f"its copy took over {int(not NT)} seconds") in b.out and late in b.kept() and not b.left(), b.out + b.err + str(b.left()))
if not NT: b = large(*GOOD, many=True); ok("so is one of over 200,000 files", b.out.startswith("Saved:") and "over 200,000 files" in b.out and not b.left(), b.out + b.err + str(b.left()))
if os.name != "nt" and os.getuid():
    for clone in (False, True): b = large("Read it: `cat data/shut.csv`", unread=True, clone=clone, ran=["cat data/shut.csv"]); ok("a file that could not be copied is a part that is missing" + ", in a clone" * clone, b.out.startswith("Saved:") and "was not in the copy" in b.out, b.out + b.err)
b = large("Check: `make chekc`"); ok("a command that is not what was run is broken in a large project too", b.out.startswith("Broken: step 1 is not what worked") and not b.kept(), b.out)
b = large(*GOOD, worktree=True, history=True); ok("a worktree of a large project is tried", b.out.startswith("Saved:") and b.same and not b.left(), b.out + b.err)
if sys.platform == "darwin":
    b = large("Copy it: `cp data/big.bin data/b2.bin`", "Then run `cat dist/none.txt`", ran=["cp data/big.bin data/b2.bin", "cat dist/none.txt"], clone=True); ok("a Mac clones all of it, so that a broken step is called broken", b.out.startswith("Broken: step 2") and "ended with 1" in b.out and b.same and not b.left(), b.out + b.err)
    b = large("Change it: `printf x >> data/big.bin`", ran=["printf x >> data/big.bin"], clone=True); ok("and writing to the clone leaves the real file", b.out.startswith("Saved:") and "Not tried" not in b.out and b.same, b.out + b.err)
b = large("Set the version in `VERSION`.", "Then run `cp data/big.bin b2`", ran=["cp data/big.bin b2"]); o = b.run("--next", env=b.env); ok("--next still knows that a part is missing", b.out.startswith("Step 1 is yours") and o.startswith("Saved:") and (there or "was not in the copy" in o), b.out + o + b.err)
# -- never copied: the home folder, what holds it, ~/.claude and what lies in it, however the path is written
def link(at, to):
    if NT: subprocess.run(["cmd", "/c", "mklink", "/J", str(at), str(to)], capture_output=True, check=True)
    else: at.symlink_to(to)
    return at
def kept_away(name, at, env={}, away=True):      # away=False: it is copied, but nothing of ~/.claude is
    b = Box().ran(*RUN).draft(["Set the version in `VERSION`.", GOOD[4]]); (b.c / "private.md").write_text("mine"); (b.c / "plugins/x").mkdir(parents=True)
    with tempfile.TemporaryDirectory() as far:      # copies and links lie beside what is copied, not in it
        b.far = Path(far).resolve(); b.tmp = b.far / "tmp"; b.tmp.mkdir(); b.proj = at(b); o = b.run(*W, env={k: str(b.root / v) for k, v in env.items()}); left = b.left()
        ok(name, "Not tried: none of its steps: this folder is your home folder" in o and not left if away else o.startswith("Step 1 is yours") and left and list(b.tmp.rglob("copy/VERSION")) and not list(b.tmp.rglob("private.md")), o + b.err + str(left))
kept_away("a session in the home folder: nothing is copied", lambda b: b.home)
kept_away("nor in a folder that holds the home folder, as /Users does", lambda b: b.root)
kept_away("nor in ~/.claude itself", lambda b: b.c)
kept_away("nor in a folder of ~/.claude", lambda b: b.c / "plugins/x")
kept_away("nor through a link to ~/.claude", lambda b: link(b.far / "l", b.c))
kept_away("nor through a link to a folder of it", lambda b: link(b.far / "l", b.c / "plugins/x"))
kept_away("nor through a link to a folder that holds the home folder", lambda b: link(b.far / "l", b.root))
if (Box().home / ".CLAUDE").exists(): kept_away("nor with other capitals", lambda b: b.home / ".CLAUDE/Plugins")
kept_away("nor the folder ~/.claude really lies in, where it is a link", lambda b: ((b.root / "dots").mkdir(), b.c.rename(b.root / "dots/claude"), link(b.c, b.root / "dots/claude"), b.root / "dots")[-1])
kept_away("nor in the folder CLAUDE_CONFIG_DIR names", lambda b: ((b.root / "conf/x").mkdir(parents=True), b.root / "conf/x")[-1], env={"CLAUDE_CONFIG_DIR": "conf"})
kept_away("nor in a worktree whose git folder is ~/.claude/.git", lambda b: (git(b.c, "init", "-q"), git(b.c, "add", "private.md"), git(b.c, "commit", "-qm", "x"), git(b.c, "worktree", "add", "-q", str(b.root / "tree")), b.root / "tree")[-1])
kept_away("a project in the home folder is copied as before", lambda b: Path(shutil.copytree(b.proj, b.home / "work")), away=False)
kept_away("so is one with a link of its own to ~/.claude", lambda b: (link(b.proj / ".claude", b.c), b.proj)[-1], away=False)
kept_away("and one with such a link further down, with blanks and brackets in its name", lambda b: ((b.proj / "a b").mkdir(), link(b.proj / "a b/l [x]", b.c), b.proj)[-1], away=False)
kept_away("nor when a project without git is opened through a link", lambda b: ((b.root / "plain").mkdir(), (b.root / "plain/VERSION").write_text("1\n"), link(b.root / "plain/in", b.c), link(b.far / "l", b.root / "plain"))[-1], away=False)
b = Box(); o = b.run(name="../x"); o2 = b.run(name="none"); ok("a wrong name, and no draft", o.startswith("Not tried: a skill's name") and o2.startswith("Not tried: write the draft"), o + o2)
# -- a letter whose bytes hold A0: with no language set, =~ in Git Bash takes that byte for a blank (guard-lastbyte)
BARE = {k: "" for k in ("LANG", "LC_ALL", "LC_CTYPE")}; b = Box().ran("bash dati\u00e0/run").draft(["Run `bash dati\u00e0/run`"]); (b.proj / "dati\u00e0").mkdir(); (b.proj / "dati\u00e0/run").write_bytes(b"echo git push\necho x > SHIPPED\n"); o = b.run(*W, env=BARE)
ok("a script in a folder with such a letter is looked through before it is run", o.startswith("Saved:") and "run has a command in it that may reach out" in o, o + b.err)
def inner(what, *a): return subprocess.run([BASH, "-c", '. "$0" status > /dev/null; . "${0%/*}/lib/note.sh"; . "${0%/*}/lib/try.sh"; . "${0%/*}/lib/try-commit.sh"; NAME=x; ' + what, SI.as_posix(), *a], capture_output=True, cwd=b.proj, env={**os.environ, "HOME": str(b.home), "USERPROFILE": str(b.home), **BARE}).stdout.decode("utf-8", "replace").strip()
ok("what stands behind VAR=value, or is the rest of a name, is no argument", [inner('try_arg "$1"; echo $?', x) for x in ("K=voil\u00e0x ", "K=voil\u00e0x python3 ", "npm run voil\u00e0", "node voil\u00e0", "grep voil\u00e0 ")] == ["1", "1", "1", "1", "0"])
ok("a skill's own script that was run from such a folder counts as run", inner('RAN=("bash /srv/voil\u00e0/x/a.sh"); try_known "bash ~/.claude/skills/x/a.sh"; echo $?') == "0")
ok("a copy inside of such a folder does not reach out, one to another folder does", inner('for x in "$@"; do [[ $x =~ $TRY_RM ]]; printf $?; done', "cp dati\u00e0/x out", "cp x /srv/dati\u00e0") == "10")
ok("a command behind VAR=value in a step's text is found whole", inner('SC=(); try_spans 0 "Run \\`K=/srv/voil\u00e0/x make all\\`."; printf %s "${SC[0]:-}"') == "K=/srv/voil\u00e0/x make all")
# a name that ends in .exe, .cmd or .bat, as Windows has it, is the bare name wherever a list of names is asked
OUT = 'TRY_DIR=/none; TRY_CWD="$PWD"; BOX=(); for x in "$@"; do try_out "$x"; printf $?; done'
ok("it reaches out like the bare name", inner(OUT, *(x := ["curl.exe example.com/x", "/c/Windows/System32/curl.exe example.com/x", "CURL.EXE example.com/x", "'C:/Program Files/x/ssh.exe' host uptime", '"C:\\Program Files\\x\\scp.Exe" a host:/x', "git.exe fetch", "X=1 wget.exe example.com", "true && gh.exe release list", "npm.cmd publish", "gcloud.cmd run x", "rm.exe -r x"])) == "0" * len(x), inner(OUT, *x))
ok("a file of such a name reaches nowhere", inner(OUT, *(x := ["ls dist/tool.exe", "cat curl.exe.txt", "python.exe build.py", "cp a.exe b.exe"])) == "1" * len(x), inner(OUT, *x))
for f, s in {"bin/up": "#!/bin/sh\ncurl.exe example.com/up\n", "bin/far": "#!/bin/sh\nRM.EXE -r /srv/x\n", "bin/plain": "curl example.com/up\n", "package.json": '{\n  "scripts": {\n    "ship": "vercel.cmd --prod"\n  }\n}\n'}.items(): (b.proj / f).write_bytes(s.encode())
ok("also in a script, and in one that such a name starts", inner(OUT, *(x := ["bin/up", "bin/far", "bash.exe bin/plain", "'C:/Program Files/Git/bin/bash.exe' bin/plain", "make.exe ship", "npm.cmd run ship"])) == "0" * len(x), inner(OUT, *x))
ok("an input stands for no script behind such a name", [inner('try_arg "$1"; echo $?', x) for x in ("python.exe ", '"C:/x y/python.exe" ', "/c/x/PYTHON.EXE ", "env.exe X=1 ", "npm.cmd run ", "python.exe a.py ", "git.exe tag ")] == ["1", "1", "1", "1", "1", "0", "0"], [inner('try_arg "$1"; echo $?', x) for x in ("python.exe ", '"C:/x y/python.exe" ', "/c/x/PYTHON.EXE ", "env.exe X=1 ", "npm.cmd run ", "python.exe a.py ", "git.exe tag ")])
ok("it only reads where the bare name does", inner('for x in "$@"; do try_looks "$x"; printf $?; done', "git.exe log --oneline", "ls -l 'dist/a.exe' | GREP.EXE x", "bin/git.exe log", "git.exe log --output=x", '"/x/git.exe" log') == "00111")
# no sandbox on a Linux that could have one: said once, with how to get it, and nothing where the user can do nothing
def linux(bwrap=None, **kernel):      # what is said, with a made-up /proc/sys and a bwrap that works (0), does not (1) or is not there
    d = Path(tempfile.mkdtemp(dir=b.root)); (d / "bin").mkdir(); [((d / k.replace("__", "/")).parent.mkdir(parents=True, exist_ok=True), (d / k.replace("__", "/")).write_bytes(f"{v}\n".encode())) for k, v in kernel.items()]
    if bwrap is not None: (d / "bin/bwrap").write_bytes(f"#!/bin/sh\nexit {bwrap}\n".encode()); (d / "bin/bwrap").chmod(0o755)
    return inner('OSTYPE=linux-gnu; BOX=(); PATH="$(cd "$2" && pwd)"; try_unboxed "$1"', d.as_posix(), (d / "bin").as_posix())
UB = {"kernel__apparmor_restrict_unprivileged_userns": 1, "user__max_user_namespaces": 9999}
ok("no bwrap: said, with the package", "needs a sandbox" in linux() and "install the package bubblewrap" in linux() and "AppArmor" not in linux(), linux())
ok("no bwrap on Ubuntu: the profile is named too", "install the package bubblewrap" in linux(**UB) and "AppArmor profile for bwrap" in linux(**UB), linux(**UB))
ok("bwrap is there and Ubuntu does not let it: only the profile is named", "AppArmor profile for bwrap" in linux(1, **UB) and "install" not in linux(1, **UB), linux(1, **UB))
ok("nothing where the user can do nothing: bwrap fails for another reason, or the kernel lets nobody", [linux(1), linux(user__max_user_namespaces=0), linux(kernel__unprivileged_userns_clone=0)] == ["", "", ""], [linux(1), linux(user__max_user_namespaces=0)])
ok("nor on another system", inner('OSTYPE=msys; BOX=(); PATH=/none; try_unboxed /none; OSTYPE=darwin; try_unboxed /none; echo end') == "end")
# without a sandbox no step is run at all, and one that is found but does not start is none (experiment 323)
def bare(mode="auto", bwrap="no-bwrap"):      # a plugin that does not find the Mac's sandbox, and looks for BWRAP in place of bwrap
    b = Box(mode); plug = b.root / "plug"; shutil.copytree(SI.parent.parent, plug); f = plug / "hooks/lib/try.sh"; t = f.read_bytes(); assert t.count(b"/usr/bin/sandbox-exec ]") == 1 and t.count(b"command -v bwrap") == 2
    f.write_bytes(t.replace(b"/usr/bin/sandbox-exec ]", b"/none/sandbox-exec ]").replace(b"command -v bwrap", b"command -v " + bwrap.encode())); return b, {"si": plug / "hooks/si.sh", "env": {"OSTYPE": "linux-gnu", "CLAUDE_PLUGIN_ROOT": plug.as_posix(), "PATH": PATH0}}
NONE = "Not tried: none of its steps: there is no sandbox here"
b, e = bare(); git(b.proj, "worktree", "add", "-q", "-b", "side", str(b.proj / "wt")); b.ran("git -C wt commit --allow-empty -m 'x'", "touch \"$OLDPWD/m\"", "ls").draft(["Do it: `git -C wt commit --allow-empty -m 'x'`", "And: `touch \"$OLDPWD/m\"`", "Look: `ls`"], inputs="none"); was = b.state(); o = b.run(**e)
ok("without a sandbox no step is run, the skill is kept and says so", o.startswith("Saved:") and NONE in o and "Not tried when this skill was made" in b.kept() and b.state() == was and not b.left(), o + b.err + b.kept())
said = lambda: [l.split(" new skill release: ")[1] for l in (b.c / "self-improve/log.md").read_text().splitlines() if " new skill release: " in l]
ok("and the log does not say that it was tried", len(said()) == 1 and said()[0].startswith("not tried: none of its steps: there is no sandbox here"), said())
b, e = bare(); o = b.ran(*RUN).draft(["Say hello.", "Run `nothere --x`"], inputs="none").run(**e); ok("nor compared with what was run: nothing is refused for its steps", o.startswith("Saved:") and NONE in o, o + b.err)
b, e = bare(); o = b.draft(GOOD, head="---\nname: release\n---\n").run(*W, **e); ok("what needs no run is still looked at", o.startswith("Broken: ") and "description" in o, o + b.err)
b, e = bare(bwrap="bwrap"); d = b.root / "bin"; d.mkdir(); (d / "bwrap").write_bytes(b"#!/bin/sh\nexit 1\n"); (d / "bwrap").chmod(0o755); e["env"]["PATH"] = str(d) + os.pathsep + PATH0; o = b.ran(*RUN).draft(GOOD).run(*W, **e); ok("a sandbox that does not start is none", o.startswith("Saved:") and NONE in o and not b.left(), o + b.err)
b, e = bare(bwrap="bwrap"); d = b.root / "bin"; d.mkdir(); (d / "bwrap").write_bytes(b'#!/bin/sh\nwhile [ $# -gt 0 ]; do case "$1" in true|bash|git|sh) exec "$@" ;; esac; shift; done\n'); (d / "bwrap").chmod(0o755); e["env"]["PATH"] = str(d) + os.pathsep + PATH0; o = b.ran(*RUN).draft(GOOD).run(*W, **e); ok("nor is one that starts and holds nothing", o.startswith("Saved:") and NONE in o and not b.left(), o + b.err)
b, e = bare(); b.ran(*RUN).draft(["Set the version in `VERSION`.", GOOD[4]]); o = b.run(*W); o2 = b.run("--next", **e); ok("nor after --next, when it is gone by then", o.startswith("Step 1 is yours") and o2.startswith("Saved:") and "Not tried: the rest of its steps: there is no sandbox here" in o2 and not b.left(), o + o2 + b.err); ok("which the log says too", len(said()) == 1 and said()[0].startswith("not tried: the rest of its steps: there is no sandbox here"), said())
if not NT and not Path("/.dockerenv").exists():
    for mode in ("auto", "ask"):
        b, e = bare(mode); b.ran(*RUN).draft(GOOD); o = [b.run(*W, **e)] + ([b.run(*W, "--ok", **e)] if mode == "ask" else []); b.draft(GOOD, name="again"); o.append(b.run(*W, name="again", **e)); ok(f"{mode} mode: how to get one is said once, not again for the next skill", ["needs a sandbox" in x for x in o] == [True] + [False] * (len(o) - 1) and all("needs a sandbox" not in b.kept(n) for n in ("release", "again")), "\n".join(o) + b.err)
if not NT:
    b = Box(); far = b.root / "far"; far.mkdir(); (far / "log.md").write_bytes(b"one\n"); (b.proj / "shared").symlink_to(far); git(b.proj, "add", "shared"); git(b.proj, "commit", "-qm", "link")
    b.ran("git checkout -- .").draft(["Put it back: `git checkout -- .`", "Edit shared/log.md"], inputs="none"); o = b.run(); d = next(b.tmp.glob("si-try.*"), b.root) / "copy"; ok("a link that git brought back is gone before a step done by hand", "Step 2 is yours" in o and d.exists() and not (d / "shared").is_symlink() and (b.proj / "shared").is_symlink(), o + b.err)
if not NT: b = Box().ran("git status --short").draft(["Look: `git status --short`"], inputs="none"); (b.proj / ".git/config").rename(b.root / "team"); (b.proj / ".git/config").symlink_to(b.root / "team"); was = (b.root / "team").read_bytes(); o = b.run(); ok("the script itself does not write through a config that is a link", (b.root / "team").read_bytes() == was and o.startswith("Saved:"), o + b.err)
if not NT: b = Box().ran("ls").draft(["Look: `ls`"], inputs="none"); (b.proj / "shut").mkdir(); (b.proj / "shut/a").write_text("a"); (b.proj / "shut").chmod(0o555); o = b.run(); (b.proj / "shut").chmod(0o755); ok("a read-only folder of the project is not left behind in the copy", o.startswith("Saved:") and not b.left(), o + b.err + str(b.left()))
b = Box().ran("git commit --allow-empty -m 'x'").draft(["Do it: `git commit --allow-empty -m 'x'`"], inputs="none"); was = b.state(); o = b.run(env={"GIT_DIR": (b.proj / ".git").as_posix(), "GIT_INDEX_FILE": (b.proj / ".git/index").as_posix()}); ok("nor does GIT_DIR lead it to the real repository", o.startswith("Saved:") and "Not tried" not in o and b.state() == was, o + b.err)
# -- a job that is stopped on Windows while it starts other programs
if NT:
    HALF = '. "$0"; for i in 1 2 3 4 5 6; do set -m; ( while :; do ( : ); done ) > /dev/null 2>&1 & p=$!; set +m; sleep 0.5; win_stop "$p"; wait "$p"; echo "$i"; done'
    with tempfile.TemporaryFile() as f:      # a file and no pipe: what is left behind would keep a pipe open
        try: subprocess.run([BASH, "-c", HALF, (SI.parent / "lib/stop.sh").as_posix()], stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.DEVNULL, timeout=90)
        except subprocess.TimeoutExpired: f.write(b" and no more after 90 seconds")
        f.seek(0); o = f.read().decode()
    ok("a job that is stopped while it starts a program is not waited for: no half-started one is left", o.split() == list("123456"), o)
bad = [r for r in results if not r[1]]
for name, good, detail in bad: print("FAIL", name, "\n    ", detail.strip()[:900])
print(f"{len(results) - len(bad)}/{len(results)} passed"); sys.exit(1 if bad else 0)
