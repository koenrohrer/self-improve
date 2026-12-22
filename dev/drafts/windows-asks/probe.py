"""Experiment NNN: ask mode and AGENTS.md on Windows without Git Bash. python3 -I probe.py <plugin of r> <plugin of v>, with SEED, from the top of a checkout that has the tests of v in dev/. One JSON line per part, counts and times only.
Every system: files. Windows with Git Bash: also locks and both. Windows with every bash taken away: alone, and app where Claude Code is installed (GitHub's machine only: it puts PowerShell 7 out of the way).
PART names one part, so that they can run side by side on several machines."""
import contextlib, io, json, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path("dev").resolve())); NT = os.name == "nt"; T = Path(tempfile.mkdtemp()).resolve(); ARMS = {}; PART = os.environ.get("PART", "")
for x, p in zip("rv", sys.argv[1:3]):
    ARMS[x] = T / x / "plugin"; shutil.copytree(p, ARMS[x])
    for f in ARMS[x].rglob("*"): os.utime(f, (1.7e9, 1.7e9))        # both arms get the same file dates
os.environ.update(SI_PLUGIN=str(ARMS["v"]), PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1")
for k, v in (("SEED", "1"), ("N", "1000"), ("SEQ", "24"), ("LOCK", "400")): os.environ.setdefault(k, v)
seen = []; t0 = time.time()
def ok(name, good, detail=""): seen.append((name, bool(good)))
def say(part, **k): print(json.dumps({"part": part, "seed": os.environ["SEED"], **k, "seconds": round(time.time() - t0)}), flush=True)
def run(module, name, call):
    if PART not in ("", name): return
    sys.argv = [module]; t = __import__(module); t.ok = ok; seen.clear(); t.COUNT.clear()
    with contextlib.redirect_stdout(io.StringIO()): call(t)
    say(name, **t.COUNT, checks=len(seen), passed=sum(g for _, g in seen), **{"first failed": [n[:160] for n, g in seen if not g][:8]} if name != "app" else {x: {"checks": sum(n.startswith(x) for n, _ in seen), "passed": sum(g for n, g in seen if n.startswith(x))} for x in ("r, ", "v, ")})
read = lambda x: {f.relative_to(ARMS[x]).as_posix(): re.sub(rb"\b0\.2\.\d+\b", b"VERSION", f.read_bytes()).replace(b"\r\n", b"\n") for f in ARMS[x].rglob("*") if f.is_file()}; a, b = read("r"), read("v"); H = "hooks/hooks.json"
every = lambda d: [(e, g.get("matcher"), h) for e, gs in json.loads(d[H])["hooks"].items() for g in gs for h in g["hooks"]]; h, i = every(a), every(b); ps = lambda l: [x for x in l if x[1] == "PowerShell"]
if PART in ("", "files"): say("files", **{"files of r": len(a), "changed or gone in v": sorted(k for k in a if a[k] != b.get(k)), "new in v": sorted(set(b) - set(a)), "entries for the PowerShell tool": [len(ps(h)), len(ps(i))], "the same command, without a filter": [x[2] for x in ps(i)] == [x[2] for x in i if x[1] == "Bash"], "all other entries the same": [x for x in h if x[1] != "PowerShell"] == [x for x in i if x[1] != "PowerShell"]})
if NT and Path(r"C:\Program Files\Git\bin\bash.exe").exists():
    run("test_windows", "locks", lambda t: t.locks()); run("test_windows", "both", lambda t: t.both())
elif NT:
    run("test_windows", "alone", lambda t: t.alone())
    if shutil.which("claude") and os.environ.get("GITHUB_ACTIONS"): run("test_windows_app", "app", lambda t: t.both_shells({"r, ": ARMS["r"], "v, ": ARMS["v"]}))
shutil.rmtree(T, ignore_errors=True)
