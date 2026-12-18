"""Read-only app-server tool and stop rehearsal. See mac_hosts.md."""
from http.server import HTTPServer
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import threading

from P2b_transport import require, session
from probe_pretool import Sink

EVENTS = ["SessionStart", "UserPromptSubmit", "PreToolUse", "PostToolUse", "Stop"]


class Script(Sink):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.path != "/v1/responses" or len(self.server.calls) >= 2:
            return self.send_error(400)
        self.server.calls.append((self.headers.get("thread-id"), body))
        if len(self.server.calls) == 1:
            if not any(t.get("name") == "exec_command" for t in body["tools"]):
                return self.send_error(400)
            cmd = """printf '%s%s %s' amber jay "$CODEX_THREAD_ID" """
            args = json.dumps(dict(cmd=cmd, login=False))
            return self.send_item(dict(type="function_call", name="exec_command", arguments=args,
                                       id="fc_test", call_id="call_test", status="completed"), "resp_one")
        self.send_item(dict(type="message", role="assistant", status="completed", id="msg_test",
                            content=[dict(type="output_text", text="Done.", annotations=[])]), "resp_two")


def capture():
    home = Path.home()
    require((home / "offline-fixture").exists() and Path.cwd() == home / "work", "fixture")
    event = json.load(sys.stdin)
    require(event["cwd"] == str(Path.cwd()), "event cwd")

    def shape(value):
        if isinstance(value, dict):
            return {key: shape(item) for key, item in value.items()}
        if isinstance(value, list):
            return [shape(item) for item in value]
        return type(value).__name__

    with (home / "events").open("a") as out:
        print(json.dumps([event["hook_event_name"], event["session_id"], shape(event)]), file=out)
    print("{}")


def trial(home, server):
    cfg, work = home / ".codex", home / "work"
    cfg.mkdir()
    work.mkdir()
    (home / "offline-fixture").touch()
    env = dict(PATH="/usr/bin:/bin:/opt/homebrew/bin", HOME=str(home), USERPROFILE=str(home),
               SHELL="/bin/bash", CODEX_HOME=str(cfg), TMPDIR=str(home), NO_PROXY="127.0.0.1",
               GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null")
    print(subprocess.check_output(["codex", "--version"], cwd=work, env=env, text=True,
                                  stderr=subprocess.DEVNULL).strip())
    conf = cfg / "config.toml"
    conf.write_text(f"""
project_doc_max_bytes = 0
model_provider = "fixture"
model = "gpt-5.5"
[model_providers.fixture]
name = "fixture"
base_url = "http://127.0.0.1:{server.server_port}/v1"
wire_api = "responses"
request_max_retries = 0
stream_max_retries = 0
[analytics]
enabled = false
""")
    cmd = shlex.join([sys.executable, "-B", str(Path(__file__).resolve()), "--hook"])
    hooks = {e: [dict(hooks=[dict(type="command", command=cmd)])] for e in EVENTS}
    (cfg / "hooks.json").write_text(json.dumps(dict(hooks=hooks)))
    commands = {e[0].lower() + e[1:]: cmd for e in EVENTS}
    for trust in ("untrusted", "trusted"):
        server.calls = []
        (home / "events").write_text("")
        _, tid, events = session(env, work, commands, trust)
        rows = [json.loads(line) for line in (home / "events").read_text().splitlines()]
        print(trust, [name for name, _, _ in rows])
        require([name for name, _, _ in rows] == (EVENTS if trust == "trusted" else [])
                and all(sid == tid for _, sid, _ in rows), "receipts")
        require([sid for sid, _ in server.calls] == [tid, tid], "requests")
        output, = [m["output"] for m in server.calls[1][1]["input"]
                   if m.get("call_id") == "call_test" and "output" in m]
        print("executed", "amberjay" in output, "bound", "amberjay " + tid in output)
        require("amberjay" in output, "shell sentinel absent")
        require(any(e["method"] == "turn/completed" and e["params"]["turn"]["status"] == "completed"
                    for e in events), "turn failed")
        if trust == "untrusted":
            entries = session(env, work, commands, trust, inspect_only=True)
            with conf.open("a") as out:
                for h in entries.values():
                    print(f'[hooks.state.{json.dumps(h["key"])}]', file=out)
                    print(f'trusted_hash = {json.dumps(h["currentHash"])}', file=out)
        else:
            for name, _, shape in rows:
                print(name, shape)


if __name__ == "__main__":
    if sys.argv[1:] == ["--hook"]:
        capture()
    else:
        with tempfile.TemporaryDirectory() as tmp, HTTPServer(("127.0.0.1", 0), Script) as sink:
            threading.Thread(target=sink.serve_forever, daemon=True).start()
            try:
                trial(Path(tmp).resolve(), sink)
            finally:
                sink.shutdown()
