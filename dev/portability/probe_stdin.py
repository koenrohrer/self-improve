"""F53. Offline Codex stdin visibility control. No model or store access.
Use a fresh Linux profile and read-only sandbox. A setup failure is inconclusive.
"""
from http.server import ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
import threading

from probe_app_server import require, session
from probe_pretool import Sink, deny


# A length readback distinguishes actual consumption from terminal echo.
COMMAND = 'IFS= read -r line && printf "read-count=%s\\n" "${#line}"'
MARK = "violet-input-marker"


def observe():
    home = Path.home()
    event = json.load(sys.stdin)
    if (home / "work" != Path.cwd() or not (home / "offline-fixture").is_file()
            or Path(os.environ["CODEX_HOME"]) != home / ".codex"):
        return deny("codex", "wrong profile")
    with (home / "observed").open("a") as out:
        out.write(json.dumps([event["session_id"], event["tool_use_id"], event["tool_name"],
                              MARK in json.dumps(event)]) + "\n")
    if event["tool_name"] != "Bash" or event["tool_input"]["command"] != COMMAND:
        return deny("codex", "unexpected call")


def feed_args(output):
    match = re.search(r"session ID (\d+)", output)
    if match:
        return dict(session_id=int(match[1]), chars=MARK + "\n", yield_time_ms=1000)


class InputSink(Sink):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        results = [m["output"] for m in body["input"] if "output" in m and "call_id" in m]
        self.server.history.append(results)
        if len(self.server.history) == 1:
            return self.call("launch", "exec_command",
                             dict(cmd=COMMAND, tty=True, login=False, yield_time_ms=250))
        if len(self.server.history) == 2 and len(results) == 1:
            args = feed_args(results[0])
            if args:
                return self.call("feed", "write_stdin", args)
        self.send_item(dict(type="message", id="msg_end", role="assistant", status="completed",
                            content=[dict(type="output_text", text="END", annotations=[])]), "resp_end")

    def call(self, name, tool, args):
        self.send_item(dict(type="function_call", name=tool, call_id=name, id="fc_" + name,
                            status="completed", arguments=json.dumps(args)), "resp_" + name)


def run(home, server):
    work, config = home / "work", home / ".codex"
    work.mkdir()
    config.mkdir()
    (home / "offline-fixture").touch()
    env = dict(HOME=str(home), USERPROFILE=str(home), PATH=os.environ["PATH"],
               CODEX_HOME=str(config), TMPDIR=str(home), NO_PROXY="127.0.0.1")
    print(subprocess.check_output(["codex", "--version"], cwd=work, env=env, text=True,
                                  stderr=subprocess.DEVNULL).strip())
    control = feed_args("Process running with session ID 12345")
    require(control["session_id"] == 12345 and feed_args("Process exited with code 0") is None,
            "wrong session selection")
    direct = subprocess.run(["bash", "-c", COMMAND], cwd=work, env=env,
                            input=control["chars"], text=True, timeout=5, check=True, capture_output=True)
    require(direct.stdout == f"read-count={len(MARK)}\n", "readback control failed")
    config_file = config / "config.toml"
    config_file.write_text(f"""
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
    command = shlex.join([sys.executable, str(Path(__file__).resolve()), "--observe"])
    hooks = {"PreToolUse": [{"hooks": [{"type": "command", "command": command}]}]}
    (config / "hooks.json").write_text(json.dumps({"hooks": hooks}))
    commands = {"preToolUse": command}
    hook = session(env, work, commands, "untrusted", inspect_only=True)["preToolUse"]
    with config_file.open("a") as out:
        out.write(f'\n[hooks.state.{json.dumps(hook["key"])}]\n')
        out.write(f'trusted_hash = {json.dumps(hook["currentHash"])}\n')

    def lifecycle(send, until, events):
        send("thread/start", {"cwd": str(work), "sandbox": "read-only",
                              "approvalPolicy": "never", "ephemeral": True}, 3)
        tid = until("id", 3)["result"]["thread"]["id"]
        send("turn/start", {"threadId": tid, "input": [{"type": "text", "text": "Fixture"}]}, 4)
        turn = until("method", "turn/completed")["params"]
        require(turn["threadId"] == tid and turn["turn"]["status"] == "completed", "failed turn")
        completed = [e["params"]["run"]["status"] for e in events if e["method"] == "hook/completed"]
        require(completed == ["completed"], "unexpected hook sequence")
        return tid

    server.history = []
    tid = session(env, work, commands, "trusted", lifecycle=lifecycle)
    seen = [json.loads(line) for line in (home / "observed").read_text().splitlines()]
    require(seen == [[tid, "launch", "Bash", False]], "hook coverage changed")
    require(not list(work.iterdir()), "worktree changed")
    if (len(server.history) == 2 and len(server.history[1]) == 1
            and "bwrap: loopback: Failed to create NETLINK_ROUTE socket" in server.history[1][0]):
        print("INCONCLUSIVE: sandbox initialization failed before read. No input sent.")
        raise SystemExit(77)
    require(len(server.history) == 3 and len(server.history[-1]) == 2, "no interactive session")
    result = server.history[-1][-1]
    require("Process exited with code 0" in result and f"read-count={len(MARK)}" in result,
            "input consumption unconfirmed")
    print("Input consumed. Only launch triggered PreToolUse.")


if __name__ == "__main__":
    if sys.argv[1:] == ["--observe"]:
        observe()
    elif not sys.argv[1:]:
        with tempfile.TemporaryDirectory() as tmp, ThreadingHTTPServer(("127.0.0.1", 0), InputSink) as server:
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                run(Path(tmp), server)
            finally:
                server.shutdown()
