"""What a Claude Code from before the hooks' "args" (2.1.139) does with the entry that has them: python probe_old.py <plugin>. On GitHub's Windows only. It would start cmd.exe with nothing to do, and that reads the hook's input as commands."""
import json, os, shutil, subprocess, sys, tempfile, threading
from pathlib import Path
sys.path.insert(0, "dev"); import test_windows_app as w
if not os.environ.get("GITHUB_ACTIONS"): sys.exit(__doc__)
t = Path(tempfile.mkdtemp(prefix="old")).resolve(); home = t / "home"; proj = t / "proj"; src = t / "repo"; src.mkdir(); home.mkdir(); proj.mkdir(); shutil.copytree(sys.argv[1], src / "plugin"); shutil.copytree(w.REPO / ".claude-plugin", src / ".claude-plugin")
env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC", "GITHUB_", "RUNNER_", "ACTIONS_")) and k.upper() not in ("HOME", "PSMODULEPATH")}
env.update(USERPROFILE=str(home), ANTHROPIC_BASE_URL="http://127.0.0.1:8768", ANTHROPIC_API_KEY="not-a-key", CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", DISABLE_AUTOUPDATER="1", CLAUDE_CODE_USE_POWERSHELL_TOOL="1")
srv = w.ThreadingHTTPServer(("127.0.0.1", 8768), w.Server); threading.Thread(target=srv.serve_forever, daemon=True).start(); exe = shutil.which("claude")
def cc(*a): q = subprocess.run([exe, *a], capture_output=True, env=env, cwd=proj, timeout=300, stdin=subprocess.DEVNULL); return (q.stdout + q.stderr).decode("utf-8", "replace")
market = json.loads((w.REPO / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))["name"]; print(cc("--version").strip(), "| bash:", bool(shutil.which("bash"))); cc("plugin", "marketplace", "add", str(src)); print(cc("plugin", "install", f"self-improve@{market}").strip()[-300:])
for i, c in enumerate(("Write-Output 'a & echo ran> ran0.txt & rem b'", "Write-Output 'a \" & echo ran> ran1.txt & rem b'", "Write-Output 1")):
    w.OLD[0] = 0; w.PLAN[:] = [["PowerShell", {"command": c}]]; w.SEEN.clear(); out = cc("-p", "go", "--output-format", "stream-json", "--verbose", "--include-hook-events", "--permission-mode", "bypassPermissions"); r = w.results() if w.SEEN else []
    h = [[x.get("hook_event"), x.get("outcome"), x.get("exit_code"), (x.get("stdout") or "")[:200], (x.get("stderr") or "")[:200]] for x in map(json.loads, (l for l in out.splitlines() if '"hook_response"' in l))]
    print(json.dumps({"command": i, "the tool was there": bool(w.SEEN) and "PowerShell" in w.SEEN[-1]["tools"], "the hook's input was run": sorted(p.name for p in proj.glob("ran*")), "answer": (r[-1] if r else out[-300:])[:120], "hooks": h}), flush=True)
