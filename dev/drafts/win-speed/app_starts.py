"""What the real Claude Code says about the hooks of one PowerShell command, by folder: python app_starts.py <plugin>. On GitHub's machines only; the model's server is a stand-in."""
import json, os, shutil, subprocess, sys, tempfile, threading
from pathlib import Path
sys.path.insert(0, "dev"); import test_windows_app as w
if not os.environ.get("GITHUB_ACTIONS"): sys.exit(__doc__)
t = Path(tempfile.mkdtemp(prefix="as ")).resolve(); home = t / "home"; C = home / ".claude"; src = t / "repo"; src.mkdir(); shutil.copytree(sys.argv[1], src / "plugin"); shutil.copytree(w.REPO / ".claude-plugin", src / ".claude-plugin")
vars_ = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC", "GITHUB_", "RUNNER_", "ACTIONS_")) and k.upper() not in ("HOME", "PSMODULEPATH")}
vars_.update(USERPROFILE=str(home), HOME=str(home), ANTHROPIC_BASE_URL="http://127.0.0.1:8767", ANTHROPIC_API_KEY="not-a-key", CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", DISABLE_AUTOUPDATER="1", CLAUDE_CODE_USE_POWERSHELL_TOOL="1")
srv = w.ThreadingHTTPServer(("127.0.0.1", 8767), w.Server); threading.Thread(target=srv.serve_forever, daemon=True).start(); exe = shutil.which("claude")
def cc(*a, cwd=t): return subprocess.run([exe, *a], capture_output=True, env=vars_, cwd=cwd, timeout=300, stdin=subprocess.DEVNULL).stdout.decode("utf-8", "replace")
market = json.loads((w.REPO / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))["name"]; print(cc("--version").strip()); cc("plugin", "marketplace", "add", str(src)); print(cc("plugin", "install", f"self-improve@{market}").strip()[-200:])
for name in ("proj", "a & b (1)", "x!y%PATH%", "home/.claude/worktrees/w", "home/.claude/rules", "home/.claude/skills/s", "home/.claude/Rules/deep er"):
    d = t / name; d.mkdir(parents=True, exist_ok=True); w.OLD[0] = 0; w.PLAN[:] = [["PowerShell", {"command": f"'token: {w.KEY}' > z.md"}]]; w.SEEN.clear()
    out = cc("-p", "go", "--output-format", "stream-json", "--verbose", "--include-hook-events", "--permission-mode", "bypassPermissions", cwd=d); r = w.results() if w.SEEN else []
    seen = [[h.get("outcome"), h.get("exit_code"), (h.get("stdout") or "")[:60], (h.get("stderr") or "")[:200]] for h in map(json.loads, (l for l in out.splitlines() if '"hook_response"' in l)) if h.get("hook_event") == "PreToolUse"]
    print(json.dumps({"folder": name, "written": (d / "z.md").exists(), "answer": (r[-1] if r else "none")[:90], "hooks": seen, "says error": [l[:300] for l in out.splitlines() if "hook error" in l.lower()][:2]}), flush=True)
