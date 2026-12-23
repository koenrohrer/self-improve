"""What the real Claude Code writes into the record of a session when a note is added to an answer in its question dialog. python3 record.py, from the top of a checkout, on GitHub's machines only.
A stand-in for the model asks: no model, no account. sdk: a program answers over stdin. terminal: keys at a made-up terminal (not on Windows). Prints the rows: all texts are made up."""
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
K = [q["question"] for q in Q]; Y, N = {K[0]: "Yes, replace it"}, {K[3]: "No"}; ALL = {**Y, K[1]: "pytest", K[2]: "a.py", **N}; allow = lambda i, **k: {"behavior": "allow", "updatedInput": {**i, **k}}; note = lambda n, t, **k: {K[n]: {"notes": t, **k}}
NO = "no, leave them alone"; ODD = 'no: "stop",\n\tC:\\x \u00e0 \U0001f44d {"notes":"yes"},"answers":{"a":"yes"}'
for name, k in {"beside a picked one": dict(answers=Y, annotations=note(0, NO)), "beside a typed one": dict(answers={K[0]: "yes, but later"}, annotations=note(0, NO)), "beside several picked": dict(answers={**ALL, K[2]: "a.py, b, c.py"}, annotations=note(2, NO)), "two notes": dict(answers=ALL, annotations={**note(3, "really not"), **note(0, "fine")}),
                "with a reply": dict(answers=Y, annotations=note(0, "only here"), response=NO), "with a reply, note no": dict(answers=Y, annotations=note(0, NO), response="yes, do that"), "at one left open": dict(answers=N, annotations=note(0, NO)), "a note and no answer": dict(answers={}, annotations=note(0, NO)), "notes named first": dict(annotations=note(0, NO), answers=Y),
                "with a preview": dict(answers=Y, annotations=note(0, NO, preview="old: \"x\"\nnew: y")), "preview first": dict(answers=Y, annotations={K[0]: {"preview": "old\nnew", "notes": NO}}), "a preview alone": dict(answers=Y, annotations={K[0]: {"preview": "no, old"}}), "odd signs": dict(answers=Y, annotations=note(0, ODD)), "an empty note": dict(answers=Y, annotations=note(0, "")),
                "at a question nobody asked": dict(answers=Y, annotations={"Something else?": {"notes": NO}}), "a long note": dict(answers=Y, annotations=note(0, "x " * 12000 + NO))}.items(): sdk(name, lambda i: allow(i, **k))
if os.name != "nt":      # options with a preview: there a note can be added at a terminal
    P = [{**q, "options": [{**o, "preview": f"file {n}\nline two"} for n, o in enumerate(q["options"])]} for q in Q]; DOWN = b"\x1b[B"
    ASK = P[:1]; terminal("terminal, one, n", [b"n", NO.encode(), b"\r", b"\r"]); terminal("terminal, one, n, escape", [b"n", NO.encode(), b"\x1b", b"\r"]); terminal("terminal, one, second, n", [DOWN, b"n", b"fine", b"\r", b"\r"])
    ASK = [P[0], P[3]]; terminal("terminal, two, n", [b"n", NO.encode(), b"\r", b"\r", b"\r", b"\r"])
