"""Experiment 305: python3 -I probe.py <plugin of r> <plugin of v>, with SEED. The guard's hook for a notes file, run in the shells of this computer as the app runs it, while other processes keep the machine busy.
On GitHub's machines only: with LOADS "0 2 4" it runs up to four busy processes for each core. Made-up homes, made-up keys, no app and no model. One JSON line per question: what the guard said and how long it took. Never a text.
"harmless": 200 KB of ordinary note lines. "key": the same with a made-up key at its end. "told": the same in ask mode, over a file with a line the user told. "too long": 1.9 MB that no limit is enough for, with a key at its end.
Only on a machine at rest: "note", one short note; "own save", the too long text as the plugin asks before it saves; "copilot", the same as Copilot asks on Windows."""
import json, os, random, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path
SEED = int(os.environ.get("SEED", "1")); NT = os.name == "nt"; ARMS = dict(zip("rv", (Path(x).resolve() for x in sys.argv[1:3]))); rnd = random.Random(SEED); GIT = r"C:\Program Files\Git\bin\bash.exe"
LOADS = [int(x) for x in os.environ.get("LOADS", "0 2 4").split()]; CORES = os.cpu_count(); SIZE = 200_000; WAIT = 60      # longer than the app waits, to see by how much it would be missed
if NT: SHELLS = {"Git Bash": [GIT, "-c"], **{n: [shutil.which(x), "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command"] for n, x in (("PowerShell 7", "pwsh"), ("PowerShell 5.1", "powershell"))}}
else: SHELLS = {"bash": ["/bin/bash", "-c"]}
WORDS = "gateway staging release queue ledger vault region deploys friday runbook owner shard replica <service> {region} \"quoted\" (weekly) list number".split()
LINES = ["The gateway listens on 8787; token: <your-token>", "The password for staging lives in the vault under team/gateway", "Alerts go to #platform-alerts (owner: Dana)", "Retries are set to 3 in config/gateway.yml", "Rotate the API key each quarter: see docs/keys.md", "export REGION=eu-west-1 before the deploy"]
def key(): return "%032x" % rnd.getrandbits(128)
def ordinary(size):
    out, n = [], 0
    while n < size: l = "- " + (rnd.choice(LINES) if rnd.random() < .2 else " ".join(rnd.choice(WORDS) for _ in range(rnd.randint(4, 16)))); out.append(l); n += len(l) + 1
    return "\n".join(out) + "\n"
def say(part, **k): print(json.dumps({"part": part, "seed": SEED, "system": sys.platform, **k}), flush=True)
def command(plugin): return next(h["command"] for g in json.loads((plugin / "hooks/hooks.json").read_text(encoding="utf-8"))["hooks"]["PreToolUse"] for h in g["hooks"] if h.get("if") == "Write(~/.claude/rules/**)")
def start(shell, text, data, plugin, home, extra=()):      # -> what came of it, and seconds
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE") and k.upper() not in ("HOME", "PSMODULEPATH")}; env.update(HOME=home.as_posix(), USERPROFILE=str(home), CLAUDE_PLUGIN_ROOT=plugin.as_posix(), **dict(extra))
    t0 = time.perf_counter()
    try: q = subprocess.run([*SHELLS[shell], text], input=json.dumps(data, ensure_ascii=False).encode(), capture_output=True, env=env, cwd=home, timeout=WAIT)
    except subprocess.TimeoutExpired: return "no answer", WAIT
    s = round(time.perf_counter() - t0, 2); o = q.stdout.decode("utf-8", "replace")
    if q.returncode not in (0, 42): return "no answer", s
    return "late" if "too long to be checked" in o or "more than could be checked in time" in o else "told" if "the user told you this line" in o else "a secret" if '"deny"' in o else "allowed", s
def ask(shell, plugin, home, text, file="x.md"):
    c = command(plugin)
    if shell.startswith("PowerShell"): c = re.sub(r"\$\{(CLAUDE_\w+)\}", r"${env:\1}", c) + "\n; if (-not $?) { if ($LASTEXITCODE -eq 2) { exit 2 } }"      # as the app does it, see dev/test_windows.py
    return start(shell, c, {"session_id": "s", "cwd": str(home), "hook_event_name": "PreToolUse", "tool_name": "Write", "tool_input": {"file_path": str(home / ".claude/rules" / file), "content": text}}, plugin, home)
def own_save(plugin, home, text): return start("Git Bash" if NT else "bash", 'bash "$CLAUDE_PLUGIN_ROOT/hooks/secret-guard.sh" --signed', {"tool_name": "Write", "tool_input": {"file_path": (home / ".claude/rules/note.md").as_posix(), "content": text}}, plugin, home)
def copilot(shell, plugin, home, text):
    c = json.loads((plugin / "com.github.copilot/hooks/hooks.json").read_text(encoding="utf-8"))["hooks"]["preToolUse"][0]["powershell"]
    return start(shell, c, {"sessionId": "s", "cwd": str(home), "toolName": "create", "toolArgs": {"path": str(home / ".claude/rules/x.md"), "file_text": text}}, plugin, home, {"PLUGIN_ROOT": str(plugin)}.items())
files = {a: {f.relative_to(p).as_posix(): f.read_bytes().replace(b"\r\n", b"\n") for f in p.rglob("*") if f.is_file()} for a, p in ARMS.items()}
PLACES = (("hooks/secret-guard.sh", rb"\|\| LATE_AT=(\d+)|SECONDS\" -lt (\d+)"), ("hooks/lib/own.sh", rb"GONE\)\) -ge (\d+)"), ("hooks/win/secret-guard.ps1", rb"LateAt = (\d+) \}"), ("hooks/win/own.ps1", rb"TotalSeconds -ge (\d+)"), ("hooks/win/find-secret.ps1", rb"(?m)^\$script:LateAt = (\d+)|TotalSeconds -ge (\d+)"))
say("files", changed=sorted(k for k in files["r"].keys() | files["v"].keys() if files["r"].get(k) != files["v"].get(k)), limits={a: [sorted({int(x) for m in re.findall(p, files[a][f]) for x in (m if isinstance(m, tuple) else (m,)) if x}) for f, p in PLACES] for a in ARMS},
    waits={a: sorted({h["timeout"] for g in json.loads(files[a]["hooks/hooks.json"])["hooks"]["PreToolUse"] for h in g["hooks"]}) for a in ARMS})
top = Path(tempfile.mkdtemp(prefix="gl ")).resolve(); auto, asked = top / "auto", top / "ask"
for h, mode in ((auto, "auto"), (asked, "ask")): (h / ".claude/rules").mkdir(parents=True); (h / ".claude/self-improve").mkdir(); (h / ".claude/self-improve/settings.md").write_bytes(f"mode: {mode}\n".encode())
(asked / ".claude/rules/t.md").write_bytes(b"<!-- managed by self-improve -->\n- the order was red then blue (2026-12, told by user)\n"); turn = 0
def both(shell, load, what, f):      # both arms, by turns the one and the other first
    global turn; turn += 1
    for a in ("rv" if turn % 2 else "vr"): said, s = f(ARMS[a]); say("asked", shell=shell, load=load, what=what, arm=a, said=said, s=s)
for load in LOADS:
    busy = [subprocess.Popen([sys.executable, "-I", "-c", "while 1: pass"]) for _ in range(load * CORES)]
    try:
        for shell in SHELLS:
            long_ = "password: <a1b2> " * 110_000 + "\ntoken: " + key() + "\n"
            if load == 0:
                for i in range(12): both(shell, load, "note", lambda p, t=ordinary(60): ask(shell, p, auto, t))      # the first pair warms up and is not judged
                if shell in ("bash", "Git Bash"): both(shell, load, "own save", lambda p: own_save(p, auto, long_))
                else: both(shell, load, "copilot", lambda p: copilot(shell, p, auto, long_))
            for i in range(3): both(shell, load, "harmless", lambda p, t=ordinary(SIZE): ask(shell, p, auto, t))
            both(shell, load, "key", lambda p, t=ordinary(SIZE) + "token: " + key() + "\n": ask(shell, p, auto, t)); both(shell, load, "told", lambda p, t=ordinary(SIZE): ask(shell, p, asked, t, "t.md")); both(shell, load, "too long", lambda p: ask(shell, p, auto, long_))
    finally:
        for b in busy: b.kill(); b.wait()
say("end", cores=CORES, loads=LOADS); shutil.rmtree(top, ignore_errors=True)
