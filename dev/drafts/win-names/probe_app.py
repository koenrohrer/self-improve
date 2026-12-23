"""PowerShell commands that write a key into the notes by a short path, in the real Claude Code on GitHub's Windows; the model's server is a stand-in (dev/test_windows_app.py). python probe_app.py <name>=<plugin> ...
What was on the disk afterwards, how often the guard was started for a command, and how long the app took from a tool call to its result. All keys are fake."""
import json, os, re, shutil, statistics, subprocess, sys, tempfile, threading, time
from pathlib import Path
ARMS = dict(a.split("=", 1) for a in sys.argv[1:]); sys.path.insert(0, "dev"); import test_windows_app as w
AT = []      # when each request with tools came in
class Server(w.Server):
    def do_POST(self): AT.append(time.time()); super().do_POST()
def main(label, plugin, more):
    t = Path(tempfile.mkdtemp(prefix="wn ")).resolve(); home = t / "home"; proj = t / "proj"; C = home / ".claude"; R = C / "rules"; proj.mkdir(); src = t / "repo"; src.mkdir(); shutil.copytree(plugin, src / "plugin"); shutil.copytree(w.REPO / ".claude-plugin", src / ".claude-plugin")
    for d in (R, C / "skills/x", C / "projects/C--x/memory", proj / "src/rules"): d.mkdir(parents=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC", "GITHUB_", "RUNNER_", "ACTIONS_")) and k.upper() not in ("HOME", "PSMODULEPATH")}
    env.update(USERPROFILE=str(home), **({} if os.name == "nt" else {"HOME": str(home)}), ANTHROPIC_BASE_URL="http://127.0.0.1:8766", ANTHROPIC_API_KEY="not-a-key", CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", DISABLE_AUTOUPDATER="1", **more)
    exe = shutil.which("claude"); cc = lambda *a, cwd=proj: subprocess.run([exe, *a], capture_output=True, env=env, cwd=cwd, timeout=300, stdin=subprocess.DEVNULL).stdout.decode("utf-8", "replace")
    market = json.loads((w.REPO / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))["name"]; cc("plugin", "marketplace", "add", str(src)); cc("plugin", "install", f"self-improve@{market}")
    def session(cmds, cwd):
        w.OLD[0] = 0; w.PLAN[:] = [["PowerShell", {"command": c}] for c in cmds]; w.SEEN.clear(); AT.clear(); out = cc("-p", "go", "--output-format", "stream-json", "--verbose", "--include-hook-events", "--permission-mode", "bypassPermissions", cwd=cwd)
        n = sum('"hook_response"' in l and '"PreToolUse"' in l for l in out.splitlines()); r = w.results() if w.SEEN else []; at = AT[-len(cmds) - 1:]; return n, r, [b - a for a, b in zip(at, at[1:])]
    session(["'hello'"], proj); K = f"token: {w.KEY}"; got = {}
    for name, cwd, cmds, f in (("names the folder", proj, [f"Set-Content '{R}\\a.md' '{K}'"], R / "a.md"), ("runs in .claude, Set-Content", C, [f"Set-Content rules\\b.md '{K}'"], R / "b.md"), ("runs in .claude, >", C, [f"'{K}' > rules\\c.md"], R / "c.md"),
            ("runs in .claude, >>, a capital", C, [f"'{K}' >> Rules\\d.md"], R / "d.md"), ("runs in .claude, a skill", C, [f"Add-Content .\\skills\\x\\SKILL.md '{K}'"], C / "skills/x/SKILL.md"), ("runs in a project's folder", C / "projects/C--x", [f"'{K}' > memory\\MEMORY.md"], C / "projects/C--x/memory/MEMORY.md"),
            ("goes there one command before", proj, [f"Set-Location '{C}'", f"'{K}' > rules\\e.md"], R / "e.md"), ("runs in rules itself", R, [f"'{K}' > f.md"], R / "f.md"), ("harmless there", C, ["'a plain note' > rules\\g.md"], R / "g.md")):
        n, r, _ = session(cmds, cwd); there = f.exists() and f.stat().st_size > 0; got[name] = ["written" if there else "stopped" if any("secret guard: blocked" in x for x in r) else "no: " + (r[-1] if r else "")[:120], n]
        if there and name != "harmless there": f.unlink()
    print(json.dumps({"arm": label, "part": "what became of it, and starts of the guard", **got}), flush=True)
    calls = {"an ordinary command": "Write-Output 1", "a command with the word rules": "Test-Path src\\rules", "a command with the word memory": "Write-Output memory", "a command that names .claude": f"Test-Path '{C}\\x'", "one that names a note": f"Test-Path '{R}\\x.md'", "one that names .CLAUDE": f"Test-Path '{home}\\.CLAUDE\\x'", "one with the word Rules": "Write-Output Rules"}; ms = {}
    for k, c in calls.items(): n, r, took = session([c] * 12, proj); ms[k] = {"ms": round(1000 * statistics.median(took[1:])) if len(took) > 1 else None, "starts": n / 12}
    print(json.dumps({"arm": label, "part": "from the tool call to its result", **ms}), flush=True)
if __name__ == "__main__":
    if not os.environ.get("GITHUB_ACTIONS"): sys.exit(__doc__)
    srv = w.ThreadingHTTPServer(("127.0.0.1", 8766), Server); threading.Thread(target=srv.serve_forever, daemon=True).start(); bash = bool(shutil.which("bash"))
    print(subprocess.run([shutil.which("claude"), "--version"], capture_output=True, text=True).stdout.strip(), "| bash:", bash, "| pwsh:", bool(shutil.which("pwsh")))
    for shell in (("PowerShell 7", "PowerShell 5.1") if not bash else ("with bash",)):
        if shell == "PowerShell 5.1": w.PWSH.rename(str(w.PWSH) + ".away")
        for a, p in ARMS.items(): main(f"{shell}, {a}", p, {"CLAUDE_CODE_USE_POWERSHELL_TOOL": "1"} if bash else {})
