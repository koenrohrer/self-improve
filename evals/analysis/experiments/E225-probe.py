"""Experiment 225: Windows without Git Bash. python3 -I E225-probe.py <plugin of r> <plugin of v>, with SEED, with the tests of v in the folder dev beside its plugin. One JSON line per part, counts and times only.
Every system with a bash: files, shells, ms. Windows with Git Bash: also both. Windows with every bash taken away: alone, and app where Claude Code is installed (GitHub's machine only: it puts PowerShell 7 out of the way)."""
import contextlib, io, json, os, re, shutil, statistics, subprocess, sys, tempfile, time
from pathlib import Path
sys.dont_write_bytecode = True; DEV = Path(sys.argv[2]).resolve().parent / "dev"; sys.path.insert(0, str(DEV)); NT = os.name == "nt"; T = Path(tempfile.mkdtemp()).resolve(); ARMS = {}
for x, p in zip("rv", sys.argv[1:3]):
    ARMS[x] = T / x / "plugin"; shutil.copytree(p, ARMS[x])
    for f in ARMS[x].rglob("*"): os.utime(f, (1.7e9, 1.7e9))        # both arms get the same file dates
os.environ.update(SI_PLUGIN=str(ARMS["v"]), PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1"); os.environ.setdefault("SEED", "1"); os.environ.setdefault("N", "8000"); os.environ.setdefault("SEQ", "12")
BASH = "/bin/bash" if not NT else r"C:\Program Files\Git\bin\bash.exe"; seen = []; t0 = time.time()
def ok(name, good, detail=""): seen.append((name, bool(good)))
def say(part, **k): print(json.dumps({"part": part, "seed": os.environ["SEED"], **k, "seconds": round(time.time() - t0)}), flush=True)
def run(module, *parts):
    sys.argv = [module]; t = __import__(module); t.ok = ok
    for p in parts:
        seen.clear(); t.COUNT.clear()
        with contextlib.redirect_stdout(io.StringIO()): p(t)
        say(p.__name__, **t.COUNT, checks=len(seen), passed=sum(g for _, g in seen), **{"first failed": [n[:160] for n, g in seen if not g][:8]} if p.__name__ != "app" else {x: {"checks": sum(n.startswith(x) for n, _ in seen), "passed": sum(g for n, g in seen if n.startswith(x))} for x in ("r, ", "v, ")})
def both(t): t.both()
def alone(t): t.alone()
def app(t): t.both_shells({"r, ": ARMS["r"], "v, ": ARMS["v"]})
if Path(BASH).exists():
    read = lambda x: {f.relative_to(ARMS[x]).as_posix(): re.sub(rb"\b0\.2\.\d+\b", b"VERSION", f.read_bytes()) for f in ARMS[x].rglob("*") if f.is_file()}; a, b = read("r"), read("v"); H = "hooks/hooks.json"
    every = lambda d: [(e, g.get("matcher"), h) for e, gs in json.loads(d[H])["hooks"].items() for g in gs for h in g["hooks"]]; h, i = every(a), every(b); rest = lambda c: {k: v for k, v in c.items() if k != "command"}
    say("files", **{"files of r": len(a), "changed or gone in v": sorted(k for k in a if a[k] != b.get(k)), "new in v": sorted(set(b) - set(a)), "hooks of r": len(h), "hooks of v": len(i),
        "hooks that begin with the whole hook of r": sum((e, m, rest(c)) == (f, n, rest(d)) and d["command"].startswith('echo "\\" <# " >/dev/null\n' + c["command"] + "\nexit\n") for (e, m, c), (f, n, d) in zip(h, i))})
    for lang in ("C", "en_US.UTF-8"):
        q = subprocess.run([sys.executable, str(DEV / "test_hook_text.py")], capture_output=True, text=True, env={**os.environ, "LANG": lang}); m = re.search(r"^(\d+)/(\d+) passed, in (.*)", q.stdout, re.M); say("shells", LANG=lang, passed=int(m[1]), of=int(m[2]), shells=len(m[3].split(", ")))
    ms = {}; (T / "home").mkdir(); env = {**os.environ, "HOME": str(T / "home"), "USERPROFILE": str(T / "home")}
    for name, event, body in (("prompt", "UserPromptSubmit", {"prompt": "run the tests"}), ("rules", "SessionStart", {}), ("guard", "PreToolUse", {"tool_name": "Write", "tool_input": {"file_path": (T / "home").as_posix() + "/.claude/rules/a.md", "content": "a plain note"}})):
        c = {x: next(k["command"] for e, _, k in every(d) if e == event) for x, d in (("r", a), ("v", b))}; took = {"r": [], "v": []}
        for n in range(41):
            for x in ("rv", "vr")[n % 2]:
                s = time.time(); subprocess.run([BASH, "-c", c[x]], input=json.dumps({"session_id": "s", "cwd": str(T), **body}).encode(), capture_output=True, cwd=T, env={**env, "CLAUDE_PLUGIN_ROOT": ARMS[x].as_posix()})
                if n: took[x].append(time.time() - s)
        ms[name] = {x: round(1000 * statistics.median(took[x]), 1) for x in took}
    say("ms", **ms)
    if NT: run("test_windows", both)
elif NT:
    run("test_windows", alone)
    if shutil.which("claude") and os.environ.get("GITHUB_ACTIONS"): run("test_windows_app", app)
shutil.rmtree(T, ignore_errors=True)
