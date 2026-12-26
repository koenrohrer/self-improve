"""plant.py REPO WHERE HOW SECTIONS...: test_sync.py with a planted crash. The sync really runs up to one of its moves and is killed there (so its lock and half its work stay), and then says what a crashed Git Bash says.
WHERE: comma list of the n-th sync that is meant, counted among those of the kind HOW names. HOW: series (settle in the kill series), first (the killed sync itself), any (all others); torn: series, and a note is cut in half; other: series, silent with code 5; twice: the retry crashes too"""
import sys, threading, os, tempfile
from pathlib import Path
repo, where, how, *rest = sys.argv[1:]; sys.path.insert(0, repo + "/dev"); sys.argv = ["test_sync.py", *rest]
import test_sync as t
at = {int(x) for x in where.split(",")}; n = 0; L = threading.Lock(); run = t.Home.run; last = {}
shim = Path(tempfile.mkdtemp()) / "shim"; shim.write_text('mv() { kill -9 $$; }\n')
real = t.subprocess.run; me = threading.local()
def sub(cmd, *a, **k):
    global n
    h = getattr(me, "h", None)
    if h is None or "si.sh" not in str(cmd): return real(cmd, *a, **k)
    kind = "first" if "SHIM_AT" in k["env"] else "series" if h.spare is not None else "any"
    want = {"torn": "series", "other": "series", "twice": "series", "silent": "any"}.get(how, how)
    if kind != want or [str(x) for x in cmd[2:4]] != ["sync", "now"]: return real(cmd, *a, **k)
    with L: n += 1; i = n; hit = n in at or (how == "twice" and last.get(id(h)))
    if not hit: return real(cmd, *a, **k)
    last[id(h)] = True; k["env"] = {**k["env"], "BASH_ENV": shim.as_posix()}; q = real(cmd, *a, **k)
    q.stdout = q.stderr = b""; q.returncode = 5 if how in ("other", "silent") else t.CRASH
    if how == "torn":
        f = next(x for x in (h.c / "rules").glob("*.md") if "- " in x.read_text()); b = f.read_text().rstrip("\n"); f.write_text(b[:b.rindex("- ") + 5])
    print(f"   planted: {how}, sync {i} on {h.name}, its lock is left: {(h.c / 'self-improve/sync/lock').exists()}", flush=True); return q
def planted(self, *a, **k):
    me.h = self
    try: return run(self, *a, **k)
    finally: me.h = None
t.subprocess.run = sub; t.Home.run = planted
sys.exit(t.main())
