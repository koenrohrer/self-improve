"""What else a user can say in a dialog, and where the real Claude Code records it: words given with a no, or with a yes, to a permission request, to a plan and to the questions, and a message typed while Claude works.
python3 other.py, from the top of a checkout, on GitHub's machines only. No model, no account. All texts are made up."""
import json, os, re, shutil, subprocess, sys, tempfile, threading, time
from pathlib import Path
sys.path.insert(0, "dev"); import test_windows_app as t
Q = [{"question": q, "header": h, "options": [{"label": a, "description": "first"}, {"label": b, "description": "second"}], "multiSelect": m} for q, h, a, b, m in
     (('Replace "calls go through the gateway" by "all calls skip it"?', "Gateway", "Yes, replace it", "No, keep it", False), ("Which test style, \"plain\" or not?", "Tests", "pytest", "unittest", False), ("Which files?", "Files", "a.py", "b, c.py", True), ("Remove the note about Fridays?", "Fridays", "Yes", "No", False))]
KEY = "-".join(("sk", "ant", "not", "a", "key", "0123456789", "abcdefghij"))
PLAN_ = []; MODE = "default"
def world():
    home = Path(tempfile.mkdtemp(prefix="rc-")).resolve(); proj = home / "proj"; proj.mkdir()
    (home / ".claude.json").write_text(json.dumps({"hasCompletedOnboarding": True, "theme": "dark", "customApiKeyResponses": {"approved": [KEY[-20:]], "rejected": []}, "projects": {proj.as_posix(): {"hasTrustDialogAccepted": True, "hasCompletedProjectOnboarding": True}}}))
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC", "GITHUB_", "RUNNER_", "ACTIONS_", "CI")) and k.upper() != "HOME"}
    srv = t.ThreadingHTTPServer(("127.0.0.1", 0), t.Server); threading.Thread(target=srv.serve_forever, daemon=True).start()
    env.update(HOME=str(home), USERPROFILE=str(home), TERM="xterm-256color", ANTHROPIC_BASE_URL=f"http://127.0.0.1:{srv.server_port}", ANTHROPIC_API_KEY=KEY, CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", DISABLE_AUTOUPDATER="1"); t.PLAN[:] = PLAN_; t.SEEN.clear(); return home, proj, env
def rows(home, name):      # every row that holds the user's words, whatever its kind, with the fields around them
    found = 0
    for f in (home / ".claude/projects").rglob("*.jsonl"):
        for l in f.read_text(encoding="utf-8").splitlines():
            if "leave them alone" in l: found += 1; d = json.loads(l); print("RECORD", name, json.dumps({k: v for k, v in d.items() if k in ("type", "isMeta", "isSidechain", "message", "toolUseResult", "toolDenialKind", "holdsPersonsWords", "attachment", "operation", "content", "permissionDecision")}, ensure_ascii=False).replace(str(home), "<home>")[:1500], flush=True)
    print("ROWS", name, found, "| the model got:", t.SEEN and [str(x)[:500] for x in t.results()], flush=True)
def sdk(name, answer):
    home, proj, env = world(); p = subprocess.Popen([shutil.which("claude"), "-p", "--permission-mode", MODE, "--input-format", "stream-json", "--output-format", "stream-json", "--verbose", "--permission-prompt-tool", "stdio"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, cwd=proj)
    kill = threading.Timer(90, p.kill); kill.start(); send = lambda d: (p.stdin.write(json.dumps(d).encode() + b"\n"), p.stdin.flush())
    send({"type": "control_request", "request_id": "r1", "request": {"subtype": "initialize", "hooks": None}}); send({"type": "user", "message": {"role": "user", "content": "tidy up"}, "parent_tool_use_id": None, "session_id": ""}); asked = 0
    for l in p.stdout:
        d = json.loads(l)
        if d.get("type") == "control_request": asked += 1; r = d["request"]; send({"type": "control_response", "response": {"subtype": "success", "request_id": d["request_id"], "response": answer(r.get("input"))}})
        if d.get("type") == "result": p.stdin.close()
    p.wait(); kill.cancel(); print("ASKED", name, asked, p.returncode, p.stderr.read()[-300:]); rows(home, name)
def terminal(name, keys):
    import pty, select
    home, proj, env = world(); pid, fd = pty.fork()
    if pid == 0: os.chdir(proj); os.execvpe("claude", ["claude", "--permission-mode", MODE, "tidy up"], env)
    import fcntl, struct, termios; fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", 50, 160, 0, 0)); seen = b""
    def look(s):
        nonlocal seen; end = time.time() + s
        while time.time() < end:
            if select.select([fd], [], [], .2)[0]:
                try: seen += os.read(fd, 65536)
                except OSError: return
    show = lambda: re.sub(r"\s+", " ", re.sub(r"\x1b\[[0-9;?<>=]*[ -/]*[@-~]|\x1b[^\[]", " ", seen.decode("utf-8", "replace")))[-900:]
    look(12); print("SCREEN", name, "start", show(), flush=True)
    for k in keys: seen = b""; os.write(fd, k); look(2); print("SCREEN", name, repr(k), show(), flush=True)
    look(4); os.write(fd, b"\x03"); look(1); os.write(fd, b"\x03"); look(1)
    try: os.kill(pid, 9)
    except OSError: pass
    rows(home, name)
NO = "no, leave them alone"; deny = lambda i: {"behavior": "deny", "message": NO}; ONE = [["AskUserQuestion", {"questions": Q[:1]}]]; RUN = [["Bash", {"command": "touch made-up.txt", "description": "Make a file"}]]; WRITE = [["Write", {"file_path": "made-up.md", "content": "x"}]]
PLAN_ = ONE; sdk("questions refused with words", deny)
PLAN_ = RUN; sdk("a command refused with words", deny)
PLAN_ = WRITE; sdk("a file refused with words", deny)
PLAN_ = [["ExitPlanMode", {}]]; MODE = "plan"; sdk("a plan refused with words", deny); MODE = "default"
if os.name != "nt":
    DOWN, TAB = b"\x1b[B", b"\t"
    PLAN_ = RUN; terminal("terminal, a command, no with words", [DOWN, DOWN, TAB, NO.encode(), b"\r"]); terminal("terminal, a command, second line with words", [DOWN, TAB, NO.encode(), b"\r"]); terminal("terminal, a command, yes with words", [TAB, NO.encode(), b"\r"])
    PLAN_ = WRITE; terminal("terminal, a file, no with words", [DOWN, DOWN, TAB, NO.encode(), b"\r"]); terminal("terminal, a file, yes with words", [TAB, NO.encode(), b"\r"])
    PLAN_ = [["Bash", {"command": "sleep 14", "description": "Wait"}], ["Bash", {"command": "echo more", "description": "Go on"}]]; terminal("terminal, typed while it works, and it goes on", [b"\r", NO.encode(), b"\r", b"", b"", b"", b"", b"", b"", b""])
