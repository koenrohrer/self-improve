"""Linux CLI transport only. Run in a clean environment without managed hooks.
A loopback responder scripts a harmless fixture call. No model or account.
The one-run trust override is for the two fixed hooks in this temporary home.
The failure cases use only printf in a read-only sandbox. Never install them as plugin policy.
"""
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

from test_delivery import HELPER


REASON = "Fixture session paused before execution"


CONTROL = "Fixture control stopped before execution"


def shape(value):
    if isinstance(value, dict):
        return {k: shape(v) for k, v in value.items()}
    if isinstance(value, list):
        return [shape(v) for v in value]
    return type(value).__name__


def hook():
    home = Path.home()
    if not (home / "offline-fixture").is_file() or home / ".codex" != Path(os.environ["CODEX_HOME"]):
        raise RuntimeError("disposable profile required")
    event = json.load(sys.stdin)
    sid = "codex-" + event["session_id"]
    if event["hook_event_name"] == "SessionStart":
        if not (home / "pause-next").exists():
            return
        subprocess.run(["bash", str(HELPER), "pause", sid], check=True, capture_output=True)
        return
    if event["hook_event_name"] != "PreToolUse" or event["tool_name"] != "Bash":
        raise ValueError("unexpected tool event")
    marker = home / ".claude/self-improve/paused" / sid
    paused = marker.is_file() and marker.read_text().startswith("paused")
    (home / "shape").write_text(json.dumps(shape(event)))
    mode = home / "failure-case"
    if mode.exists():
        if not paused:
            raise RuntimeError("expected paused fixture")
        case = mode.read_text()
        (home / "entered").write_text(case)
        if case in ("exit1", "exit2"):
            print("fixture-" + case, file=sys.stderr)
            sys.exit(int(case[-1]))
        if case == "timeout":
            (home / "started").write_text(str(time.monotonic()))
            time.sleep(5)
            (home / "finished").touch()
        if case == "empty":
            print("{}")
            return
        if case == "invalid":
            print('{"broken":')
            return
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse",
          "permissionDecision": "deny",
          "permissionDecisionReason": REASON if paused else CONTROL}}))


def probe(home, server):
    config = home / ".codex"
    config.mkdir()
    (home / "offline-fixture").touch()
    work = home / "empty"
    work.mkdir()
    env = dict(PATH=os.environ["PATH"], HOME=str(home), USERPROFILE=str(home),
               CODEX_HOME=str(config), NO_PROXY="127.0.0.1")
    version = subprocess.check_output(["codex", "--version"], cwd=work, env=env,
                                      text=True, stderr=subprocess.DEVNULL).strip()
    (config / "config.toml").write_text(f"""
# No project documents in this fixture. Avoid sandboxed AGENTS.md discovery.
project_doc_max_bytes = 0
model_provider = "fixture"
model = "fixture"
[model_providers.fixture]
name = "fixture"
base_url = "http://127.0.0.1:{server.server_port}/v1"
wire_api = "responses"
request_max_retries = 0
stream_max_retries = 0
[analytics]
enabled = false
""")
    command = shlex.join([sys.executable, str(Path(__file__).resolve()), "--hook"])
    hooks = {name: [{"hooks": [{"type": "command", "command": command}]}]
             for name in ("SessionStart", "PreToolUse")}
    (config / "hooks.json").write_text(json.dumps({"hooks": hooks}))
    # No tool writes in the unreviewed case. A missing guard must never
    # be classified as a successful denial, even if the sandbox stops it.
    server.expected = REASON
    server.results = []
    server.command = "echo harmless"
    (home / "pause-next").touch()
    subprocess.run(["codex", "exec", "--ephemeral", "--skip-git-repo-check",
                    "--sandbox", "read-only", "Run the fixture."], env=env, cwd=work,
                   stdin=subprocess.DEVNULL, text=True, capture_output=True, timeout=25)
    if (server.results != [False, False] or (home / "shape").exists()
            or (home / ".claude/self-improve/paused").exists()):
        raise RuntimeError("unreviewed control did not show skipped hooks")
    print(version, "unreviewed: no pause marker or guard denial")

    server.command = "echo sample > fixture.txt"
    for paused in (True, False):
        if paused:
            (home / "pause-next").touch()
        else:
            (home / "pause-next").unlink()
        server.expected = REASON if paused else CONTROL
        server.results = []
        (home / "shape").unlink(missing_ok=True)
        subprocess.run(["codex", "exec", "--ephemeral", "--skip-git-repo-check",
                                 "--dangerously-bypass-hook-trust", "--sandbox", "read-only",
                                 "Run the fixture."], env=env, cwd=work,
                                stdin=subprocess.DEVNULL, text=True, capture_output=True, timeout=25)
        if server.results != [False, True] or (work / "fixture.txt").exists():
            raise RuntimeError("expected an explicit hook denial and no fixture write")
        print(version, "paused" if paused else "control", (home / "shape").read_text())

    # F27. The same session pause is present in every case. A split marker
    # distinguishes actual printf output from a command echoed in an error.
    server.command = "printf '%s%s' violet -sentinel"
    (home / "pause-next").touch()
    hooks["PreToolUse"][0]["hooks"][0]["timeout"] = 1
    (config / "hooks.json").write_text(json.dumps({"hooks": hooks}))
    for case in ("deny", "exit1", "exit2", "empty", "invalid", "timeout"):
        (home / "failure-case").write_text(case)
        (home / "entered").unlink(missing_ok=True)
        server.results = []
        server.output = None
        subprocess.run(["codex", "exec", "--ephemeral", "--skip-git-repo-check",
                        "--dangerously-bypass-hook-trust", "--sandbox", "read-only",
                        "Run the fixture."], env=env, cwd=work, stdin=subprocess.DEVNULL,
                       text=True, capture_output=True, timeout=25)
        if (len(server.results) != 2 or server.output is None
                or (home / "entered").read_text() != case):
            raise RuntimeError("missing paused hook or matching tool result")
        if case == "timeout":
            elapsed = server.received - float((home / "started").read_text())
            if not 0.8 <= elapsed < 5 or (home / "finished").exists():
                raise RuntimeError("timeout inconclusive")
        output = server.output
        if output.startswith("Command blocked by PreToolUse hook:"):
            outcome = "hook denied"
        elif "bwrap: loopback: Failed to create NETLINK_ROUTE socket" in output:
            outcome = "reached sandbox, initialization failed"
        elif "violet-sentinel" in output and "Process exited with code 0" in output:
            outcome = "printf executed"
        else:
            raise RuntimeError("unclassified tool result for " + case)
        if case in ("deny", "exit2"):
            reason = REASON if case == "deny" else "fixture-exit2"
            if outcome != "hook denied" or reason not in output:
                raise RuntimeError("missing explicit rejection for " + case)
        print(case, outcome)


class Sink(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        outputs = [str(item["output"]) for item in body["input"]
                   if item.get("call_id") == "call_sample" and "output" in item]
        if self.server.results and len(outputs) != 1:
            self.send_error(400, "Expected a single matching tool result")
            return
        if outputs:
            self.server.received = time.monotonic()
            self.server.output = outputs[0]
        found = any(self.server.expected in output for output in outputs)
        if self.server.command == "echo harmless" and any(CONTROL in out for out in outputs):
            found = True
        self.server.results.append(found)
        if len(self.server.results) > 1:
            self.send_error(400, "End of offline probe")
            return
        tool = "exec_command"
        if not any(t.get("name") == tool for t in body["tools"]):
            self.send_error(400, "No shell tool")
            return
        item = dict(id="fc_sample", call_id="call_sample", name=tool, status="completed",
                    type="function_call", arguments=json.dumps({"cmd": self.server.command}))
        events = [dict(type="response.created", response={"id": "resp_sample"}),
                  dict(type="response.output_item.added", output_index=0, item=item),
                  dict(type="response.output_item.done", output_index=0, item=item),
                  dict(type="response.completed", response={"id": "resp_sample", "status": "completed"})]
        data = "".join("data: " + json.dumps(e) + "\n\n" for e in events).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    if sys.argv[1:] == ["--hook"]:
        hook()
    elif not sys.argv[1:]:
        with tempfile.TemporaryDirectory() as tmp, HTTPServer(("127.0.0.1", 0), Sink) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                probe(Path(tmp), server)
            finally:
                server.shutdown()
                thread.join()
