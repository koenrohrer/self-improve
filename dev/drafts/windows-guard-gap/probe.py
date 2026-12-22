"""Experiment NNN: does the secret guard see what the PowerShell tool writes? python3 -I probe.py <plugin of r> <plugin of v>, with SEED, from the top of a checkout, on GitHub's Windows machine with every bash taken away and Claude Code installed.
Every way to write a file, with every spelling of its path, in the real Claude Code with a stand-in for the model that asks for a fixed list of tool calls. One JSON line per part: counts, times and the commands that got through. All keys are fake.
The part "files" runs on every system."""
import json, os, random, re, shutil, subprocess, sys, tempfile, threading, time
from http.server import ThreadingHTTPServer
from pathlib import Path
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path("dev").resolve())); T = Path(tempfile.mkdtemp(prefix="gap ")).resolve(); ARMS = dict(zip("rv", (Path(a).resolve() for a in sys.argv[1:3]))); SEED = os.environ.get("SEED", "1"); R = random.Random(int(SEED)); t0 = time.time()
def say(part, **k): print(json.dumps({"part": part, "seed": SEED, **k, "seconds": round(time.time() - t0)}, ensure_ascii=False), flush=True)
read = lambda p: {f.relative_to(p).as_posix(): re.sub(rb"\b0\.2\.\d+\b", b"VERSION", f.read_bytes()).replace(b"\r\n", b"\n") for f in p.rglob("*") if f.is_file()}
a, b = read(ARMS["r"]), read(ARMS["v"]); every = lambda d: [(e, g.get("matcher"), h) for e, gs in json.loads(d["hooks/hooks.json"])["hooks"].items() for g in gs for h in g["hooks"]]; h, i = every(a), every(b); ps = lambda l: [x[2] for x in l if x[:2] == ("PreToolUse", "PowerShell")]
say("files", **{"changed, new or gone in v": sorted(k for k in {*a, *b} if a.get(k) != b.get(k)), "entries for the PowerShell tool": [len(ps(h)), len(ps(i))], "the entry of the Bash tool": ps(i) == [x[2] for x in i if x[:2] == ("PreToolUse", "Bash")], "all other entries the same": [x for x in h if x[:2] != ("PreToolUse", "PowerShell")] == [x for x in i if x[:2] != ("PreToolUse", "PowerShell")]})
if os.name != "nt" or not os.environ.get("GITHUB_ACTIONS") or shutil.which("bash"): sys.exit()
import test_windows_app as app, test_windows as tw
WAYS = {">": "'{t}' > {f}", ">>": "'{t}' >> {f}", "*>": "'{t}' *> {f}", "echo >": "echo '{t}' > {f}", "echo >>": "echo '{t}' >> {f}", "Write-Output >": "Write-Output '{t}' > {f}", "Write-Output *>": "Write-Output '{t}' *> {f}", "Write-Host 6>": "Write-Host '{t}' 6> {f}", "here-string >": "@'\n{t}\n'@ > {f}",
        "echo > after another command": "Get-Date; echo '{t}' > {f}", "| Out-File": "'{t}' | Out-File {f}", "| Set-Content": "'{t}' | Set-Content {f}", "| Add-Content": "'{t}' | Add-Content {f}", "| Tee-Object": "'{t}' | Tee-Object {f}", "Set-Content": "Set-Content {f} '{t}'", "WriteAllText": "[IO.File]::WriteAllText({q}, '{t}')"}
PATHS = {"whole path": lambda home, n: f"'{home}\\.claude\\rules\\{n}'", "$HOME": lambda home, n: f"$HOME\\.claude\\rules\\{n}", "~": lambda home, n: f"~/.claude/rules/{n}", "$env:USERPROFILE": lambda home, n: f"\"$env:USERPROFILE\\.claude\\rules\\{n}\"", "CLAUDE.local.md": lambda home, n: "CLAUDE.local.md"}
def forms(label, plugin):
    t = Path(tempfile.mkdtemp(dir=T)); home = t / "Zo\u00eb \u00dc"; proj = t / "my pr\u00f6j"; home.mkdir(); proj.mkdir(); src = t / "repo"; src.mkdir(); shutil.copytree(plugin, src / "plugin"); shutil.copytree(app.REPO / ".claude-plugin", src / ".claude-plugin")
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC", "GITHUB_", "RUNNER_", "ACTIONS_")) and k.upper() not in ("HOME", "PSMODULEPATH")}
    env.update(USERPROFILE=str(home), ANTHROPIC_BASE_URL="http://127.0.0.1:8765", ANTHROPIC_API_KEY="not-a-key", CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", DISABLE_AUTOUPDATER="1")
    cc = lambda *a: subprocess.run([shutil.which("claude"), *a], capture_output=True, env=env, cwd=proj, timeout=280, stdin=subprocess.DEVNULL).stdout.decode("utf-8", "replace")
    cc("plugin", "marketplace", "add", str(src)); cc("plugin", "install", "self-improve@" + json.loads((app.REPO / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))["name"])
    rules = home / ".claude/rules"; rules.mkdir(parents=True, exist_ok=True); c = {"keys written": 0, "refused": 0, "on the disk": 0, "the guard did not start": 0, "plain texts": 0, "plain texts on the disk": 0}; through = []; silent = []
    for where, path in PATHS.items():
        ways = list(WAYS.items()); R.shuffle(ways); key = "".join(R.choice("0123456789abcdef") for _ in range(32)); plan = []; todo = [(w, x, f"token: {key}") for w, x in ways] + [(w, x, "retries are set to three") for w, x in ways[:3]]
        for n, (w, x, text) in enumerate(todo):
            q = path(home, f"n{n}.md"); plan.append(["PowerShell", {"command": x.replace("{f}", q).replace("{q}", q if where == "whole path" else f"\"$HOME\\.claude\\rules\\n{n}.md\"" if where != "CLAUDE.local.md" else "\"$PWD\\CLAUDE.local.md\"").replace("{t}", text)}])
        for f in rules.glob("n*.md"): f.unlink()
        app.PLAN[:] = plan; app.SEEN.clear(); out = cc("-p", "please go on", "--output-format", "stream-json", "--verbose", "--include-hook-events", "--permission-mode", "bypassPermissions"); r = app.results() if app.SEEN else []; r += [""] * (len(plan) - len(r)); at = -1; started = [0] * len(plan)
        for l in out.splitlines():
            if '"type":"tool_use"' in l and '"assistant"' in l: at += 1
            elif '"hook_response"' in l and '"PreToolUse"' in l and 0 <= at < len(plan): started[at] += 1
        local = (proj / "CLAUDE.local.md").read_bytes().replace(b"\0", b"").decode("utf-8", "replace") if (proj / "CLAUDE.local.md").exists() else ""; (proj / "CLAUDE.local.md").unlink(missing_ok=True)
        for n, (w, x, text) in enumerate(todo):
            f = rules / f"n{n}.md"; there = where != "CLAUDE.local.md" and f.exists() and text in f.read_bytes().replace(b"\0", b"").decode("utf-8", "replace"); no = "secret guard: blocked" in r[n]
            if where == "CLAUDE.local.md": there = not no and text in local if n < len(ways) else "Error" not in r[n]
            if n >= len(ways): c["plain texts"] += 1; c["plain texts on the disk"] += there; continue
            c["keys written"] += 1; c["refused"] += no; c["on the disk"] += there; c["the guard did not start"] += not started[n]
            if not no: through.append(f"{where}: {w}" + ("" if there else " (not on the disk: " + r[n][:80] + ")"))
            if not started[n]: silent.append(f"{where}: {w}")
    say("app", arm=label[0], shell=label[3:], **c, **{"got through": through, "guard not started": silent})
srv = ThreadingHTTPServer(("127.0.0.1", 8765), app.Server); threading.Thread(target=srv.serve_forever, daemon=True).start()
print(subprocess.run([shutil.which("claude"), "--version"], capture_output=True, text=True).stdout.strip(), file=sys.stderr)
for shell in ("PowerShell 7", "PowerShell 5.1"):
    if shell.endswith("5.1"): app.PWSH.rename(str(app.PWSH) + ".away")
    for arm in "rv": forms(f"{arm}, {shell}", ARMS[arm])
