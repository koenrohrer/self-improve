#!/usr/bin/env python3
"""Row 86: do the update of the team's notes and a sync wait five minutes too, when they stop a program? Windows only. Usage: network.py STOPS PLUGIN
The team's remote is one that never answers, so git is stopped after two seconds. The sync's own way to stop, sync_stop, ends a job that waits, as one that reads a slow folder does, and one that starts programs all the time."""
import os, socket, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
bad = 0
BASH = r"C:\Program Files\Git\bin\bash.exe"; STOPS = int(sys.argv[1]); P = Path(sys.argv[2]).resolve(); deaf = socket.socket(); deaf.bind(("127.0.0.1", 0)); deaf.listen(500)
def team(i):
    d = Path(tempfile.mkdtemp()); (d / "home/.claude/self-improve").mkdir(parents=True); t = d / "team"; t.mkdir(); (t / "a.md").write_text("- a\n"); g = lambda *a: subprocess.run(["git", "-C", str(t), "-c", "user.name=t", "-c", "user.email=t@example.com", *a], check=True, capture_output=True)
    g("init", "-q", "-b", "main"); g("add", "."); g("commit", "-qm", "a"); g("remote", "add", "origin", f"http://127.0.0.1:{deaf.getsockname()[1]}/x.git"); g("update-ref", "refs/remotes/origin/main", "HEAD"); g("branch", "-u", "origin/main")
    (d / "home/.claude/self-improve/settings.md").write_text(f"mode: ask\ncompany_notes: {t.as_posix()}\ncompany_update: on\n")
    s = time.time(); r = subprocess.run([BASH, (P / "hooks/si.sh").as_posix(), "team-update"], cwd=d, env={**os.environ, "HOME": (d / "home").as_posix(), "USERPROFILE": str(d / "home"), "CLAUDE_PLUGIN_ROOT": P.as_posix(), "SELF_IMPROVE_TEAM_WAIT": "2"}, capture_output=True, stdin=subprocess.DEVNULL); return time.time() - s, b"did not answer" in r.stdout, r.stdout[:200]
def job(kind):
    def one(i):
        s = time.time(); r = subprocess.run([BASH, "-c", f'. "$0" status > /dev/null; . "${{0%/*}}/lib/stop.sh"; . "${{0%/*}}/lib/sync.sh"; set -m; {kind} > /dev/null 2>&1 & p=$!; set +m; sleep 0.5; sync_stop "$p"; wait "$p"; echo stopped', (P / "hooks/si.sh").as_posix()], env={**os.environ, "HOME": tempfile.mkdtemp().replace("\\", "/")}, capture_output=True, stdin=subprocess.DEVNULL); return time.time() - s, r.stdout.strip().endswith(b"stopped"), r.stdout[-200:] + r.stderr[-200:]
    return one
for name, f in (("team-update, the remote never answers", team), ("sync_stop, a job that waits", job("{ sleep 600 | head -c 9; }")), ("sync_stop, a job that starts programs", job("( while :; do ( : ); done )"))):
    with ThreadPoolExecutor(4) as ex: got = list(ex.map(f, range(STOPS)))
    print(f"{name}: {sum(t > 30 for t, _, _ in got)} of {STOPS} took over 30 seconds, highest {max(t for t, _, _ in got):.0f}; {sum(not ok for _, ok, _ in got)} did not end as they should", next((x for _, ok, x in got if not ok), ""), flush=True)
    bad += sum(t > 30 or not ok for t, ok, _ in got)
sys.exit(bool(bad))
