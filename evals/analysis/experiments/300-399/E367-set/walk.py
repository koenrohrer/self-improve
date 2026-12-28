"""The README's first steps, turning off and removing, in the real Claude Code in a made-up home: walk.py. The model's server is a stand-in that asks for fixed tool calls (from dev/test_windows_app.py): no model, no account, no key.
So it shows what Claude Code hands to a model and what the plugin's commands do there, and not what a model makes of it."""
import re as _re
from pathlib import Path as _P
_repo = _P(__file__).resolve().parents[3]
exec(compile((_repo / "dev/test_windows_app.py").read_text(encoding="utf-8").split("\ndef pass_(")[0].replace("Path(__file__).resolve().parent.parent", "_repo"), "server", "exec"))
import time
_post = Server.do_POST
def _slow(self): time.sleep(1); _post(self)      # as long as a model takes at least: a stand-in that answers at once is quicker than Claude Code writes down the user's message, see early.py
Server.do_POST = _slow
srv = ThreadingHTTPServer(("127.0.0.1", 0), Server); threading.Thread(target=srv.serve_forever, daemon=True).start()
t = Path(tempfile.mkdtemp(prefix="walk ")).resolve(); home = t / "Zo\u00eb O'Neil"; proj = t / "my proj"; home.mkdir(); proj.mkdir(); R = home / ".claude/rules"
src = t / "the repo"; src.mkdir(); shutil.copytree(REPO / "plugin", src / "plugin"); shutil.copytree(REPO / ".claude-plugin", src / ".claude-plugin")
env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC", "GITHUB_", "RUNNER_", "ACTIONS_")) and k.upper() not in ("HOME", "PSMODULEPATH")}
env.update(HOME=str(home), USERPROFILE=str(home), ANTHROPIC_BASE_URL=f"http://127.0.0.1:{srv.server_port}", ANTHROPIC_API_KEY="not-a-key", CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", DISABLE_AUTOUPDATER="1")
exe = shutil.which("claude")
def cc(*a): p = subprocess.run([exe, *a], capture_output=True, env=env, cwd=proj, timeout=100, stdin=subprocess.DEVNULL); return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")
def session(text, plan=()):
    OLD[0] = 0; PLAN[:] = plan; SEEN.clear(); x = cc("-p", text, "--output-format", "stream-json", "--verbose", "--include-hook-events", "--allowedTools", "Bash", "Skill", "Write"); bad = []
    for l in x[1].splitlines():
        if '"hook_response"' in l:
            d = json.loads(l)
            if d.get("exit_code") != 0 and (d.get("hook_event"), d.get("outcome")) != ("Stop", "cancelled"): bad.append((d.get("hook_event"), d.get("exit_code"), d.get("outcome"), (d.get("stderr") or "")[:300]))
    return (SEEN[-1]["all"] if SEEN else ""), (results() if SEEN else []), bad, x
a = cc("plugin", "install", "self-improve", "--marketplace", str(src)); ok("the one line installs it", a[0] == 0, a); ID = "self-improve@" + json.loads((REPO / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))["name"]
got, r, bad, x = session("hello"); ok("first session: the rules, the welcome, no hook failed", "# Self-improvement rules" in got and "self-improve is installed." in got and not bad, (bad, got[-600:], x[1][-800:], x[2]))
ok("first session: mode ask is written down", (home / ".claude/self-improve/settings.md").exists() and "mode: ask" in (home / ".claude/self-improve/settings.md").read_text())
got, r, bad, x = session("remember that our calls go through Portkey", [["Skill", {"skill": "self-improve:capture-knowledge"}]])
ok("'remember that': the hook says it is their yes", "asking you to remember it is their yes" in got and not bad, (bad, got[-900:])); m = _re.search(r'bash \\"([^"\\]*(?:\\\\[^"\\]+)*/hooks/si\.sh)\\"', got); me = m[1].replace("\\\\", "\\") if m else ""
print("    the skill names the script as:", me.replace(str(home), "~"), flush=True); ok("the skill names a script", me, got[-1500:])
got, r, bad, x = session("remember that our calls go through Portkey", [["Bash", {"command": f"bash \"{me}\" note portkey --ok --session \"$CLAUDE_CODE_SESSION_ID\" <<'EOF'\nOur calls go through Portkey\nEOF"}]])
ok("the note command, as the skill names it, saves", r and "Saved: Our calls go through Portkey" in r[0] and not bad, (r, bad))
got, r, bad, x = session("hello again", [["Write", {"file_path": str(R / "x.md"), "content": f"token: {KEY}"}], ["Bash", {"command": f"echo 'token: {KEY}' >> ~/.claude/rules/y.md"}]]); ok("the next session has the note and no welcome", "Our calls go through Portkey" in got and "self-improve is installed." not in got and not bad, (bad, got[-600:]))
ok("the guard stops a key, by file and by shell", len(r) == 2 and all("secret guard: blocked" in y for y in r) and not (R / "x.md").exists() and not (R / "y.md").exists(), r)
a = cc("plugin", "disable", ID); got, r, bad, x = session("hello"); ok("switched off: no rules, the note still loads", a[0] == 0 and "# Self-improvement rules" not in got and "Our calls go through Portkey" in got, (a, got[-400:]))
a = cc("plugin", "enable", ID); got, r, bad, x = session("hello"); ok("switched on again: the rules are back, no welcome", a[0] == 0 and "# Self-improvement rules" in got and "self-improve is installed." not in got, (a, got[-400:]))
a = cc("plugin", "uninstall", ID); b = cc("plugin", "marketplace", "remove", ID.split("@")[1]); got, r, bad, x = session("hello"); ok("removed: no rules, the note still loads", a[0] == b[0] == 0 and "# Self-improvement rules" not in got and "Our calls go through Portkey" in got, (a, b, got[-400:]))
print(f"{sum(done)}/{len(done)} passed"); sys.exit(not all(done))
