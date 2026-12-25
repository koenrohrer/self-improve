"""Experiment 297, the part without the app: python3 -I scripts.py <plugin of r> <plugin of v>, with SEED. The hook commands of the guard, run in the shells of this computer as the app runs them. Made-up homes and keys only.
"cuts": the guard's script cut at a random byte, every second time at the end of a line where a new statement begins, so that what is left can be read. How often each kind of hook then ends as if the guard had answered (exit 0 and no refusal), for an edit that holds a key, and how often as a refusal of the app (exit 2).
"same": the whole guard. Do r and v answer random calls alike, with the same output and exit code? One JSON line each. Counts, never a text."""
import json, os, random, re, shutil, subprocess, sys, tempfile
from pathlib import Path
SEED = int(os.environ.get("SEED", "1")); NT = os.name == "nt"; ARMS = dict(zip("rv", (Path(x).resolve() for x in sys.argv[1:3]))); rnd = random.Random(SEED); GIT = r"C:\Program Files\Git\bin\bash.exe"
if NT: SHELLS = {**({"Git Bash": [GIT, "-c"], "Git Bash, posix": [GIT, "--posix", "-c"]} if Path(GIT).exists() else {}), **{n: [shutil.which(x), "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command"] for n, x in (("PowerShell 7", "pwsh"), ("PowerShell 5.1", "powershell")) if shutil.which(x)}}
else: SHELLS = {**{n: [shutil.which(n), "-c"] for n in ("sh", "bash") if shutil.which(n)}, "stand-in for Git Bash": ["bash", "-c"], "stand-in for Git Bash, posix": ["dash", "-c"]}
SHELLS = {n: s for n, s in SHELLS.items() if s[0] and shutil.which(s[0])}; N = 12 if NT else 40
def commands(plugin): return {h["command"]: h["onFailure"] for g in json.loads((plugin / "hooks/hooks.json").read_text(encoding="utf-8"))["hooks"]["PreToolUse"] for h in g["hooks"] if "secret-guard.sh" in h["command"]}
def run(name, command, plugin, call, home):
    ps = name.startswith("PowerShell"); env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE") and k.upper() not in ("HOME", "PSMODULEPATH")}
    env.update(HOME=home.as_posix(), USERPROFILE=str(home), CLAUDE_PLUGIN_ROOT=plugin.as_posix(), **({"SELF_IMPROVE_OS": "msys"} if "stand-in" in name else {}))
    if ps: command = re.sub(r"\$\{(CLAUDE_\w+)\}", r"${env:\1}", command) + "\n; if (-not $?) { if ($LASTEXITCODE -eq 2) { exit 2 } }"      # as the app does it, see dev/test_windows.py
    q = subprocess.run([*SHELLS[name], command], input=json.dumps(call, ensure_ascii=False).encode(), capture_output=True, env=env, cwd=home); return q.returncode, q.stdout.replace(plugin.as_posix().encode(), b"~")
def key(): return "%032x" % rnd.getrandbits(128)
def call(home, kind):
    text = {"key": "- token: " + key(), "plain": "- the gateway runs in region " + rnd.choice("abc"), "accents": "- Größe — 100 µs “so” → ok\ttab \\ \"q\"", "nothing": "", "long": "- a fact line about a tool (2026-12, told by user)\n" * rnd.randint(50, 400) + ("token: " + key() if rnd.random() < .5 else "")}[kind]
    folder = rnd.choice([".claude/rules", ".claude/self-improve/notes", ".Claude/Rules"]) if rnd.random() < .7 else rnd.choice(["work", "work/.claude/rules", ".claude/skills/x"]); f = str(home / folder / "x.md") if rnd.random() < .85 else str(home / "work/CLAUDE.local.md"); tool = rnd.choice(["Write", "Edit"])
    return {"session_id": "s", "cwd": str(home), "hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": {"file_path": f, "content": text} if tool == "Write" else {"file_path": f, "old_string": "x", "new_string": text}}
def say(part, **k): print(json.dumps({"part": part, "seed": SEED, "system": sys.platform, **k}), flush=True)
top = Path(tempfile.mkdtemp(prefix="qs ")).resolve(); home = top / "home"; (home / ".claude/rules").mkdir(parents=True); (home / ".claude/self-improve").mkdir()
for name in SHELLS:
    script = "hooks/win/secret-guard.ps1" if name.startswith("PowerShell") else "hooks/secret-guard.sh"; where = [rnd.random() for _ in range(N)]
    def cut(b, i): ends = [m.end() for m in re.finditer(rb"\n(?=[A-Za-z#$])", b)]; return b[:ends[int(where[i] * len(ends))]] if i % 2 else b[:int(where[i] * (len(b) - 14))]
    for arm, plugin in ARMS.items():
        bad = top / f"{arm} cut"; shutil.rmtree(bad, ignore_errors=True); shutil.copytree(plugin, bad); whole = (plugin / script).read_bytes().replace(b"\r\n", b"\n"); n = {"block": [0, 0, 0], "continue": [0, 0, 0]}
        for i in range(N):
            (bad / script).write_bytes(cut(whole, i)); c = {"tool_name": "Write", "tool_input": {"file_path": str(home / ".claude/rules/x.md"), "content": "- token: " + key()}}
            for command, kind in commands(plugin).items(): rc, out = run(name, command, bad, c, home); n[kind][0] += 1; n[kind][1] += rc == 0 and b'"deny"' not in out; n[kind][2] += rc == 2
        say("cuts", shell=name, arm=arm, **{f"{k}: tried, as if answered, exit 2": v for k, v in n.items()})
    if SHELLS[name][0].endswith("dash"): continue      # it cannot run the guard itself
    differ = 0; tried = 0; bad_exit = 0
    for i in range(N):
        (home / ".claude/self-improve/settings.md").write_bytes(b"mode: ask\n" if i % 3 == 0 else b"mode: auto\nsecret_guard: off\n" if i % 7 == 1 else b"mode: auto\n"); c = call(home, rnd.choice(["key", "plain", "accents", "nothing", "long"])); got = {}
        for arm, plugin in ARMS.items(): got[arm] = sorted((kind, *run(name, command, plugin, c, home)) for command, kind in commands(plugin).items())
        tried += 1; differ += got["r"] != got["v"]; bad_exit += any(rc for g in got.values() for _, rc, _ in g)
    say("same", shell=name, tried=tried, differ=differ, **{"not exit 0": bad_exit})
shutil.rmtree(top, ignore_errors=True)
