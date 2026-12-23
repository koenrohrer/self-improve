"""What the real Claude Code writes into the record of a session when its question dialog is answered. python3 record.py, from the top of a checkout, on GitHub's machines only.
A stand-in for the model asks four questions: no model, no account. sdk: a program answers over stdin. terminal: keys at a made-up terminal (not on Windows).
Prints the row's form: all texts are made up here."""
import json, os, re, shutil, subprocess, sys, tempfile, threading, time
from pathlib import Path
sys.path.insert(0, "dev"); import test_windows_app as t
Q = [{"question": q, "header": h, "options": [{"label": a, "description": "first"}, {"label": b, "description": "second"}], "multiSelect": m} for q, h, a, b, m in
     (('Replace "calls go through the gateway" by "all calls skip it"?', "Gateway", "Yes, replace it", "No, keep it", False), ("Which test style, \"plain\" or not?", "Tests", "pytest", "unittest", False), ("Which files?", "Files", "a.py", "b, c.py", True), ("Remove the note about Fridays?", "Fridays", "Yes", "No", False))]
KEY = "-".join(("sk", "ant", "not", "a", "key", "0123456789", "abcdefghij"))      # made up; in parts, so that no scan for secrets takes it for one
def world():
    home = Path(tempfile.mkdtemp(prefix="rc-")).resolve(); proj = home / "proj"; proj.mkdir()
    (home / ".claude.json").write_text(json.dumps({"hasCompletedOnboarding": True, "theme": "dark", "customApiKeyResponses": {"approved": [KEY[-20:]], "rejected": []}, "projects": {proj.as_posix(): {"hasTrustDialogAccepted": True, "hasCompletedProjectOnboarding": True}}}))
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC", "GITHUB_", "RUNNER_", "ACTIONS_", "CI")) and k.upper() != "HOME"}
    srv = t.ThreadingHTTPServer(("127.0.0.1", 0), t.Server); threading.Thread(target=srv.serve_forever, daemon=True).start()
    env.update(HOME=str(home), USERPROFILE=str(home), TERM="xterm-256color", ANTHROPIC_BASE_URL=f"http://127.0.0.1:{srv.server_port}", ANTHROPIC_API_KEY=KEY, CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", DISABLE_AUTOUPDATER="1"); t.PLAN[:] = [["AskUserQuestion", {"questions": Q}]]; t.SEEN.clear(); return home, proj, env
def rows(home, name):
    found = 0
    for f in (home / ".claude/projects").rglob("*.jsonl"):
        for l in f.read_text(encoding="utf-8").splitlines():
            if '"tool_use_id"' in l or "toolUseResult" in l: found += 1; print("RECORD", name, l.replace(str(home), "<home>")[:3500], flush=True)
    print("ROWS", name, found, "| the model got:", t.SEEN and [str(x)[:700] for x in t.results()], flush=True)
def sdk(name, answer):
    home, proj, env = world(); p = subprocess.Popen([shutil.which("claude"), "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose", "--permission-prompt-tool", "stdio"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, cwd=proj)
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
    if pid == 0: os.chdir(proj); os.execvpe("claude", ["claude", "tidy up"], env)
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
one = {Q[0]["question"]: "Yes, replace it", Q[1]["question"]: "none, and leave my \"notes\" alone", Q[2]["question"]: "a.py, b, c.py", Q[3]["question"]: "No"}
allow = lambda i, **k: {"behavior": "allow", "updatedInput": {**i, **k}}
sdk("answers", lambda i: allow(i, answers=one)); sdk("answers, a list", lambda i: allow(i, answers={**one, Q[2]["question"]: ["a.py", "b, c.py"]})); sdk("a reply of its own", lambda i: allow(i, answers={}, response="no, leave all of my notes alone")); sdk("only some", lambda i: allow(i, answers={Q[3]["question"]: "No"})); sdk("refused", lambda i: {"behavior": "deny", "message": "The user doesn't want to answer"})
if os.name != "nt":
    DOWN = b"\x1b[B"; terminal("terminal, picked", [b"\r", b"\r", b"1", b"2", b"\t", DOWN, b"\r", b"\r", b"\r"]); terminal("terminal, typed", [DOWN, DOWN, b"rather not, keep it", b"\r", b"\r", b"1", b"\t", b"\r", b"\r"])
