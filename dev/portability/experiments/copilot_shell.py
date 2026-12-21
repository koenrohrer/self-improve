"""Offline shell identity control. Only a fixed printf. See mac_shared.md."""
from http.server import BaseHTTPRequestHandler
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile

from copilot_plugin import ANSWER, PROMPTS, provider, require, setup

COMMAND = """printf '%s%s %s' amber jay "$COPILOT_AGENT_SESSION_ID" """
DENIAL = "Fixture declined shell"
START, PRE, POST = "sessionStart", "preToolUse", "postToolUse"


class Script(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        self.server.paths.append(self.path)
        if self.path != "/v1/chat/completions" or len(self.server.paths) > 2:
            return self.send_error(400)
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.calls.append(body["messages"])
        if not body.get("stream"):
            return self.send_error(400)
        if len(self.server.calls) == 1:
            tools = {t["function"]["name"] for t in body["tools"]}
            if "bash" not in tools:
                return self.send_error(400)
            args = json.dumps(dict(command=COMMAND, description="Print fixture id"))
            call = dict(index=0, id="call_fixture", type="function", function=dict(name="bash", arguments=args))
            delta, finish = dict(role="assistant", tool_calls=[call]), "tool_calls"
        else:
            delta, finish = dict(role="assistant", content=ANSWER), "stop"
        base = dict(id="chatcmpl-fixture", created=1700000000, model="fixture", object="chat.completion.chunk")
        chunks = [dict(index=0, delta=delta, finish_reason=None), dict(index=0, delta={}, finish_reason=finish)]
        raw = "".join("data: " + json.dumps(dict(base, choices=[part])) + "\n\n" for part in chunks)
        data = (raw + "data: [DONE]\n\n").encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def capture(name, arm):
    home = Path.home()
    event = json.load(sys.stdin)
    require((home / "offline-fixture").is_file() and Path.cwd() == home / "repo"
            and event["cwd"] == os.getenv("COPILOT_PROJECT_DIR") == str(Path.cwd()), "fixture")
    if name != START:
        require(event["toolName"] == "bash", "wrong tool")
    shape = {k: type(v).__name__ for k, v in event.items()}
    with (home / "events").open("a") as log:
        print(json.dumps([name, event["sessionId"], shape]), file=log)
    print(json.dumps({"permissionDecision": "deny", "permissionDecisionReason": DENIAL}
                     if name == PRE and arm == "deny" else {}))


def trial(home, server, arm):
    repo, env = setup(home, server)
    env.update(COPILOT_DISABLE_LOGIN_SHELL_ENV="true", SHELL="/bin/bash")
    path = home / ".copilot/hooks/shell.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    events = [START] if arm == "baseline" else [START, PRE, POST]
    hooks = {name: [dict(type="command", bash=shlex.join(
        [sys.executable, "-B", str(Path(__file__).resolve()), "--hook", name, arm]))] for name in events}
    path.write_text(json.dumps(dict(version=1, hooks=hooks)))
    result = subprocess.run(["copilot", "--trust-folder", "--no-auto-update", "--allow-tool=shell(printf:*)",
                             "-p", PROMPTS[0]], env=env, cwd=repo, capture_output=True, timeout=40)
    rows = [json.loads(line) for line in (home / "events").read_text().splitlines()]
    print(arm, "requests", len(server.calls), "events", [r[0] for r in rows])
    require(result.returncode == 0 and ANSWER.encode() in result.stdout, "command")
    require(server.paths == ["/v1/chat/completions"] * 2 and len(server.calls) == 2, "request count")
    sid = rows[0][1]
    require(sid and all(r[1] == sid for r in rows), "session mismatch")
    tool, = [m for m in server.calls[1] if m["role"] == "tool" and m["tool_call_id"] == "call_fixture"]
    output = json.dumps(tool["content"])
    print("executed", "amberjay" in output, "bound", "amberjay " + sid in output, "denial", DENIAL in output)
    if arm == "observe":
        for name, _, shape in rows:
            print(name, shape)
    if arm == "deny":
        require(DENIAL in output and "amberjay" not in output, "denial missing")
    else:
        require("amberjay " + sid in output and DENIAL not in output, "shell not bound")
    require([r[0] for r in rows] == ([START, PRE] if arm == "deny" else events), "event order")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--hook"]:
        capture(*sys.argv[2:])
    else:
        for arm in ("baseline", "observe", "deny"):
            with tempfile.TemporaryDirectory() as folder, provider(Script) as server:
                trial(Path(folder).resolve(), server, arm)
