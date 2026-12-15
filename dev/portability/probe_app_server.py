"""Run on Linux with codex app-server in a clean environment without managed hooks.
Only the exact synthetic command is approved in a temporary CODEX_HOME.
"""
import hashlib
import json
import os
from pathlib import Path
import queue
import shlex
import subprocess
import sys
import tempfile
import threading
from http.server import HTTPServer

import probe_codex_cli as cli


def require(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def session(env, work, command, trust):
    with subprocess.Popen(["codex", "app-server"], env=env, cwd=work,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL, text=True) as proc:
        events = queue.Queue()

        def read():
            for line in proc.stdout:
                events.put(json.loads(line))

        def send(method, params, number=None):
            msg = {"method": method, "params": params}
            if number is not None:
                msg["id"] = number
            proc.stdin.write(json.dumps(msg) + "\n")
            proc.stdin.flush()

        notifications = []

        def until(key, value):
            for _ in range(100):
                event = events.get(timeout=10)
                require("error" not in event, "RPC failed")
                if "method" in event:
                    notifications.append(event)
                if event.get(key) == value:
                    return event
            raise RuntimeError("missing event")

        reader = threading.Thread(target=read, daemon=True)
        reader.start()
        try:
            send("initialize", {"clientInfo": {"name": "si_probe", "version": "0.1"}}, 1)
            until("id", 1)
            send("initialized", {})
            send("hooks/list", {"cwds": [str(work)]}, 2)
            entry, = until("id", 2)["result"]["data"]
            hook, = entry["hooks"]
            require(not entry["errors"] and hook["eventName"] == "sessionStart" and
                    hook["handlerType"] == "command" and not hook["async"] and
                    not hook["isManaged"], "unexpected hook source or event")
            require(hook["command"] == command and hook["enabled"] and
                    hook["sourcePath"] == str(work.parent / ".codex/hooks.json") and
                    hook["trustStatus"] == trust, "unexpected hook")
            send("thread/start", {"cwd": str(work), "ephemeral": True,
                                  "sandbox": "read-only", "approvalPolicy": "never"}, 3)
            tid = until("id", 3)["result"]["thread"]["id"]
            send("turn/start", {"threadId": tid, "input": [
                {"type": "text", "text": "Return the word ready."}]}, 4)
            until("method", "turn/completed")
            return hook, tid, notifications
        finally:
            proc.kill()
            proc.wait(timeout=5)
            reader.join(timeout=2)


def probe(home, server):
    config = home / ".codex"
    config.mkdir()
    work = home / "empty"
    work.mkdir()
    (home / "offline-fixture").touch()
    env = dict(HOME=str(home), USERPROFILE=str(home), PATH=os.environ["PATH"],
               CODEX_HOME=str(config), NO_PROXY="127.0.0.1")
    print(subprocess.check_output(["codex", "--version"], env=env, cwd=work,
                                  stderr=subprocess.DEVNULL, text=True).strip())
    settings = home / ".claude/self-improve/settings.md"
    settings.parent.mkdir(parents=True)
    settings.write_text("deliver_codex: yes\n")
    note = home / ".claude/rules/violetchartfixture.md"
    note.parent.mkdir()
    note.write_text(cli.MARKER + "x" * cli.LIMIT)
    path = config / "config.toml"
    path.write_text(f"""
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
    command = shlex.join([sys.executable, str(Path(cli.__file__).resolve()), "--hook"])
    def configure(cmd):
        handler = {"type": "command", "command": cmd}
        (config / "hooks.json").write_text(json.dumps({"hooks": {
            "SessionStart": [{"hooks": [handler]}]}}))

    server.markers = (cli.MARKER,)
    seen = set()

    def check(trust, cmd, *, deliver=False, warn=False):
        marker, receipt = home / "ran", home / "warning"
        marker.unlink(missing_ok=True)
        receipt.unlink(missing_ok=True)
        server.expected_text = note.read_text() if deliver else None
        server.results = []
        before = note.read_bytes(), settings.read_bytes()
        hook, tid, events = session(env, work, cmd, trust)
        require(tid and tid not in seen, "thread reused")
        seen.add(tid)
        require(before == (note.read_bytes(), settings.read_bytes()), "store changed")
        count = int(deliver)
        require(server.results == [((count, count), ())], "unexpected model request")
        completed = [e["params"] for e in events if e["method"] == "hook/completed"]
        ran = trust == "trusted"
        require(len(completed) == int(ran) and marker.exists() == ran, "wrong execution")
        if ran:
            require(marker.read_text() == hashlib.sha256(tid.encode()).hexdigest(),
                    "hook session did not match the thread")
            event, = completed
            run = event["run"]
            require(event["threadId"] == tid and run["status"] == "completed" and
                    run["eventName"] == "sessionStart" and run["sourcePath"] == hook["sourcePath"],
                    "unrelated hook completion")
            warnings = [item["text"] for item in run["entries"] if item["kind"] == "warning"]
            require(warnings == ([cli.OVERFLOW] if warn else []), "wrong warning entry")
        require((receipt.read_text() if receipt.exists() else None) ==
                (cli.OVERFLOW if warn else None), "wrong local receipt")
        if not deliver:
            require(cli.MARKER not in json.dumps(events), "withheld text in events")
        print(trust, "ran", ran, "warning", warn, "delivered", deliver)
        return hook

    configure(command)
    hook = check("untrusted", command)
    # Review only our own generated definition in the disposable home.
    with path.open("a") as out:
        out.write(f'\n[hooks.state.{json.dumps(hook["key"])}]\n')
        out.write(f'trusted_hash = {json.dumps(hook["currentHash"])}\n')
    check("trusted", command, warn=True)
    settings.write_text("deliver_codex: no\n")
    check("trusted", command)
    note.write_text(cli.MARKER + "\n")
    settings.write_text("deliver_codex: yes\n")
    check("trusted", command, deliver=True)
    changed = "exec " + command
    configure(changed)
    modified = check("modified", changed)
    require(modified["currentHash"] != hook["currentHash"], "command hash unchanged")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp, HTTPServer(("127.0.0.1", 0), cli.Sink) as sink:
        thread = threading.Thread(target=sink.serve_forever, daemon=True)
        thread.start()
        try:
            probe(Path(tmp), sink)
        finally:
            sink.shutdown()
            thread.join()
