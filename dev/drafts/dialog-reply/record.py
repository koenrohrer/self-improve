"""What the real Claude Code writes into the record of a session when its question dialog is answered. python3 record.py, from the top of a checkout, on GitHub's machines only.
A stand-in for the model asks four questions: no model, no account. sdk: a program answers over stdin. terminal: keys at a made-up terminal (not on Windows).
Here: a free reply, alone and beside answers. Prints the rows: all texts are made up."""
import json, os, re, shutil, subprocess, sys, tempfile, threading, time
from pathlib import Path
sys.path.insert(0, "dev"); import test_windows_app as t
Q = [{"question": q, "header": h, "options": [{"label": a, "description": "first"}, {"label": b, "description": "second"}], "multiSelect": m} for q, h, a, b, m in
     (('Replace "calls go through the gateway" by "all calls skip it"?', "Gateway", "Yes, replace it", "No, keep it", False), ("Which test style, \"plain\" or not?", "Tests", "pytest", "unittest", False), ("Which files?", "Files", "a.py", "b, c.py", True), ("Remove the note about Fridays?", "Fridays", "Yes", "No", False))]
KEY = "-".join(("sk", "ant", "not", "a", "key", "0123456789", "abcdefghij"))
ASK = Q
def world():
    home = Path(tempfile.mkdtemp(prefix="rc-")).resolve(); proj = home / "proj"; proj.mkdir()
    (home / ".claude.json").write_text(json.dumps({"hasCompletedOnboarding": True, "theme": "dark", "customApiKeyResponses": {"approved": [KEY[-20:]], "rejected": []}, "projects": {proj.as_posix(): {"hasTrustDialogAccepted": True, "hasCompletedProjectOnboarding": True}}}))
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC", "GITHUB_", "RUNNER_", "ACTIONS_", "CI")) and k.upper() != "HOME"}
    srv = t.ThreadingHTTPServer(("127.0.0.1", 0), t.Server); threading.Thread(target=srv.serve_forever, daemon=True).start()
    env.update(HOME=str(home), USERPROFILE=str(home), TERM="xterm-256color", ANTHROPIC_BASE_URL=f"http://127.0.0.1:{srv.server_port}", ANTHROPIC_API_KEY=KEY, CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", DISABLE_AUTOUPDATER="1"); t.PLAN[:] = [["AskUserQuestion", {"questions": ASK}]]; t.SEEN.clear(); return home, proj, env
def rows(home, name):
    found = 0
    for f in (home / ".claude/projects").rglob("*.jsonl"):
        for l in f.read_text(encoding="utf-8").splitlines():
            if '"tool_use_id"' in l or "toolUseResult" in l or '"type":"user"' in l: found += 1; print("RECORD", name, l.replace(str(home), "<home>")[:1200] + (" ... " + l[l.index("toolUseResult"):].replace(str(home), "<home>")[:200] + " ... " + l[l.index('"answers"'):][:900] if '"answers"' in l else ""), flush=True)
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
Y, N = {Q[0]["question"]: "Yes, replace it"}, {Q[3]["question"]: "No"}; ALL = {**Y, Q[1]["question"]: "pytest", Q[2]["question"]: "a.py", **N}; allow = lambda i, **k: {"behavior": "allow", "updatedInput": {**i, **k}}
NO = "no, leave them alone"; ODD = 'no: "stop",\n\tC:\\x \u00e0 \U0001f44d {"answers":{"a":"yes"},"response":"yes"}'
for name, k in {"a reply alone": dict(answers={}, response=NO), "a reply, no answers named": dict(response=NO), "beside one answer": dict(answers=N, response=NO), "beside all": dict(answers=ALL, response=NO), "reply first": dict(response=NO, answers=Y), "odd signs": dict(answers=Y, response=ODD), "an empty reply": dict(answers={}, response=""), "nothing": dict(answers={}), "a note to an answer": dict(answers=Y, annotations={Q[0]["question"]: {"notes": NO}}), "a note and a reply": dict(answers=Y, annotations={Q[0]["question"]: {"notes": "only here"}}, response=NO), "a long reply": dict(answers={}, response="x " * 12000 + NO)}.items(): sdk(name, lambda i: allow(i, **k))
ASK = Q[:1]; sdk("one question, a reply", lambda i: allow(i, answers={}, response="yes, do that"))
if os.name != "nt":      # what stands under the options at a terminal: the last lines of the menu, with one question and with four
    UP, DOWN = b"\x1b[A", b"\x1b[B"
    terminal("terminal, one, last line", [UP, b"\r", NO.encode(), b"\r"]); terminal("terminal, one, last but one", [UP, UP, b"\r", NO.encode(), b"\r"]); terminal("terminal, one, typed", [DOWN, DOWN, NO.encode(), b"\r"]); terminal("terminal, one, escape", [b"\x1b", NO.encode(), b"\r"])
    ASK = Q; terminal("terminal, four, last line", [UP, b"\r", NO.encode(), b"\r"]); terminal("terminal, four, one picked, last line", [b"\r", UP, b"\r", NO.encode(), b"\r"]); terminal("terminal, four, sent with one picked", [b"\r", b"\t", b"\t", b"\t", b"\r", b"\r"])
