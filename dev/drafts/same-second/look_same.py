#!/usr/bin/env python3
"""Tests for si.sh try-skill: a new skill's steps are run once in a throwaway copy. Run: python3 dev/test_try.py
Each part below that begins with "# --" runs in a process of its own, side by side with the others (dev/check.py does it): most of the time goes into waiting. With --one everything runs here, in order."""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

NT = os.name == "nt"; BASH = os.environ.get("TEST_BASH", r"C:\Program Files\Git\bin\bash.exe") if NT else "/bin/bash"
SI = Path(os.environ['REPO']) / "plugin/hooks/si.sh"; results = []; SID = "s-try"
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


# Row 105, a look: does git miss a change when all falls into one second? Usage: REPO=<a checkout to write into> look_same.py TRIES WORKERS
# try.sh of that checkout is given two lines that write down the times in the copy, and what git holds about it when a step says "nothing to commit"
import time, concurrent.futures as cf
BY = "Co-Authored-By: Claude <noreply@anthropic.com>"; L = Path(os.environ["REPO"]) / "plugin/hooks/lib/try.sh"
def patch():
    s = L.read_text(encoding="utf-8"); MAC = sys.platform == "darwin"
    if "LOOK_TIMES" in s: return
    a = '  cp -R "$DRAFT" "$TRY_DIR/home/.claude/skills/$NAME" && TRY_CWD="$TRY_DIR/copy"'; assert s.count(a) == 1
    s = s.replace(a, '  if [ -n "${LOOK_HOLD:-}" ]; then ( cd "$TRY_DIR/copy" && perl -e "utime $LOOK_HOLD, $LOOK_HOLD, q(src/a.txt)"; perl -e "utime $((LOOK_HOLD + 1)), $((LOOK_HOLD + 1)), q(.git/index)" ); fi      # as if the file was copied in the second that git noted for it, and the index later\n  ( cd "$TRY_DIR/copy"; echo "copy: file $(stat -c "%.Y made %.W" src/a.txt), index $(stat -c %.Y .git/index), holds $(cat src/a.txt)"; git ls-files --debug src/a.txt; git ls-files -s src/a.txt ) > "$TMPDIR/LOOK_TIMES" 2>&1\n' + a)
    a = '  OUT="$(grep -v xcrun "$p.out"'; assert s.count(a) == 1
    s = s.replace(a, '  if grep -q "nothing to commit" "$p.out"; then ( cd "$TRY_DIR/copy"; echo "after: file $(stat -c "%.Y made %.W" src/a.txt), index $(stat -c %.Y .git/index), holds $(cat src/a.txt)"; git ls-files --debug src/a.txt; git -c core.trustctime=false diff --stat; git log --format="%h %s %ct" -3; git show HEAD:src/a.txt; cat "$p.sh"; cat "$p.out" ) >> "$TMPDIR/LOOK_TIMES" 2>&1; fi\n' + a)
    if MAC: s = s.replace('stat -c "%.Y made %.W"', 'stat -f "%Fm made %B"').replace("stat -c %.Y .git", "stat -f %Fm .git")
    L.write_text(s, encoding="utf-8", newline="\n")
def one(n):
    aligned = n % 3; hold = {}; b = Box().ran(f'git add -A && git commit -m "fix: two old names (again)" -m "{BY}"').draft(['Run `git add -A && git commit -m "fix: <what>"`'], inputs="<what>, what changed"); s = b.proj / "src/a.txt"
    if aligned:      # on purpose: the file, git's look at it and the swap all fall into the first part of one second
        time.sleep(1.02 - time.time() % 1); s.write_bytes(b"c\n"); git(b.proj, "commit", "-qam", "two")
    if aligned == 2: git(b.proj, "config", "core.trustctime", "false"); hold = {"LOOK_HOLD": str(int(s.stat().st_mtime))}      # Python cannot set when a file was made
    s.write_bytes(os.environ.get("SWAP", "b").encode() + b"\n"); t = time.time(); o = b.run("--with", "what=new names", env=hold); look = b.tmp / "LOOK_TIMES"
    return aligned, o.startswith("Saved:") and "Not tried" not in o, time.time() - t, o, look.read_text(errors="replace") if look.exists() else "no times"
if __name__ == "__main__":
    patch(); N = int(sys.argv[1]); seen = {}; hits = {}
    with cf.ThreadPoolExecutor(int(sys.argv[2])) as p:
        for n, (al, good, d, o, look) in enumerate(p.map(one, range(N))):
            m = re.search(r"file (\d+)\.(\d+) made (\S+), index (\d+)\.(\d+), holds (\S+)", look); c = re.search(r"mtime: (\d+):(\d+)", look)
            if n < 4: print("SAMPLE", look.replace("\n", " / "), flush=True)
            if m and c: seen.setdefault(al, []).append((int(m[1]) + float("." + m[2]) - int(c[1]) - int(c[2]) / 1e9, int(m[1]) == int(c[1]), int(m[4]) > int(m[1]), float(m[4] + "." + m[5]) >= float(m[1] + "." + m[2])))
            if not good and (al < 2 or hits.get(2, 0) < 2): print("BAD", al, o.replace("\n", " / ")[:300], "\n", look, flush=True)
            if not good: hits[al] = hits.get(al, 0) + 1
    for al, x in sorted(seen.items()):
        g = sorted(y[0] for y in x); print(f"RESULT {('as the test does it', 'from the start of a second', 'with the times set as if it was the same second')[al]}: {hits.get(al, 0)} of {len(x)} went wrong; from the time git noted to the file in the copy: least {g[0]:.2f}, middle {g[len(g) // 2]:.2f} s; in the same second {sum(y[1] for y in x)}; of all, index copied in a later second {sum(y[2] for y in x)}; index copied last {sum(y[3] for y in x)}")
