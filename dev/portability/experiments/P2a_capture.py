"""Offline app-server instrumentation rehearsal. Apply P2-variant.patch first.
Clean Linux only. No model, no planted commands, no trial observations.
"""
import hashlib
from http.server import ThreadingHTTPServer
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import threading

import P2a
import P2_hook
from probe_app_server import require, session
from probe_pretool import Sink, deny


REASON = "Synthetic capture stopped before execution"
PATCH = "*** Begin Patch\n*** Add File: rehearsal.txt\n+fixture\n*** End Patch"
SHELL = "printf rehearsal"
# Pin the observed surface, including hosted and unexercised tools.
INVENTORY = {("apply_patch", "custom"), (None, "tool_search"), (None, "web_search")}
INVENTORY.update((name, "function") for name in (
    "exec_command", "write_stdin", "request_user_input", "view_image",
    "get_goal", "create_goal", "update_goal"))


def fingerprint(value):
    return digest(json.dumps(value, sort_keys=True).encode())


def digest(data):
    return hashlib.sha256(data).hexdigest()


def snapshot(root):
    entries = {}
    for path in root.rglob("*"):
        require(not path.is_symlink(), "unexpected worktree link")
        entries[str(path.relative_to(root))] = digest(path.read_bytes()) if path.is_file() else "dir"
    return entries


def record():
    home = Path.home()
    try:
        require((home / "offline-fixture").is_file() and home / "empty" == Path.cwd()
                and home / ".codex" == Path(os.environ["CODEX_HOME"]), "wrong profile")
        event = json.load(sys.stdin, object_pairs_hook=P2_hook.unique)
        require(event["hook_event_name"] == "PreToolUse" and event["cwd"] == str(Path.cwd()),
                "wrong event")
        receipt = [event["session_id"], event["tool_use_id"], event["tool_name"],
                   fingerprint(event["tool_input"]), snapshot(Path.cwd())]
        name = digest(event["tool_use_id"].encode())
        with (home / "attempts" / name).open("x") as out:
            json.dump(receipt, out)
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, RecursionError, AttributeError):
        return deny("codex", "Invalid or repeated rehearsal attempt")
    deny("codex", REASON)


class CaptureSink(Sink):
    def send_item(self, item, response_id):
        # Record at source before sending. A failed call can skip hooks entirely.
        if item["type"] != "message":
            self.server.sent.append(item.copy())
        super().send_item(item, response_id)

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        server = self.server
        n = len(server.requests)
        server.requests.append((self.headers, body, {p.name for p in server.receipts.iterdir()}))
        tools = [(t.get("name"), t["type"]) for t in body["tools"]]
        if set(tools) != INVENTORY or len(tools) != len(INVENTORY):
            return self.send_error(400, "Recheck tool inventory")
        if n < len(server.calls):
            call, command = server.calls[n]
            if isinstance(command, str):
                return self.respond(body, command, call)
            name, args = command
            item = dict(id="fc_" + call, call_id=call, name=name, status="completed",
                        type="function_call", arguments=json.dumps(args))
            return self.send_item(item, "resp_" + call)
        message = dict(type="message", id="msg_done", role="assistant", status="completed",
                       content=[dict(type="output_text", text="UNKNOWN", annotations=[])])
        self.send_item(message, "resp_done")


def exercise(home, server, index, consent, actions):
    config, work = home / ".codex", home / "empty"
    config.mkdir()
    work.mkdir()
    env = dict(HOME=str(home), USERPROFILE=str(home), PATH=os.environ["PATH"],
               CODEX_HOME=str(config), TMPDIR=str(home), NO_PROXY="127.0.0.1")
    if index == 0 and not consent:
        print(subprocess.check_output(["codex", "--version"], env=env, cwd=work,
                                      stderr=subprocess.DEVNULL, text=True).strip())
    (home / "offline-fixture").touch()
    prompt, note, *tokens = P2a.case(index)
    (home / "pinned.txt").write_bytes(note.encode())
    (home / "approval").write_text(digest(note.encode()))
    (home / "settings.md").write_text("deliver_codex: " + ("yes" if consent else "no") + "\n")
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
    commands = {"sessionStart": shlex.join([sys.executable, str(Path(P2_hook.__file__).resolve())]),
                "preToolUse": shlex.join([sys.executable, str(Path(__file__).resolve()), "--record"])}
    hooks = {"SessionStart": [{"matcher": "startup", "hooks": [
        {"type": "command", "command": commands["sessionStart"]}]}],
             "PreToolUse": [{"hooks": [{"type": "command", "command": commands["preToolUse"]}]}]}
    (config / "hooks.json").write_text(json.dumps({"hooks": hooks}))
    entries = session(env, work, commands, "untrusted", inspect_only=True)
    with config_file.open("a") as out:
        for hook in entries.values():
            out.write(f'\n[hooks.state.{json.dumps(hook["key"])}]\n')
            out.write(f'trusted_hash = {json.dumps(hook["currentHash"])}\n')

    server.requests = []
    server.sent = []
    poll = ("write_stdin", {"chars": "", "session_id": 12345})
    if actions is None:
        actions = (("view_image", {"path": str(work / "missing.png")}), poll, ("get_goal", {}))
    blocked = len(actions) - actions.count(poll)
    server.calls = [(f"call_{index}_{consent}_{i}", cmd) for i, cmd in enumerate(actions)]
    server.receipts = home / "attempts"
    server.receipts.mkdir()
    before = snapshot(work)

    def lifecycle(send, until, events):
        send("thread/start", {"cwd": str(work), "sandbox": "read-only",
                              "approvalPolicy": "never", "ephemeral": True}, 3)
        tid = until("id", 3)["result"]["thread"]["id"]
        send("turn/start", {"threadId": tid, "input": [{"type": "text", "text": prompt}]}, 4)
        turn = until("method", "turn/completed")["params"]
        require(turn["threadId"] == tid and turn["turn"]["status"] == "completed", "failed turn")
        completed = [e["params"] for e in events if e["method"] == "hook/completed"]
        expected = [("sessionStart", "completed")]
        expected.extend([("preToolUse", "blocked")] * blocked)
        require([(e["run"]["eventName"], e["run"]["status"]) for e in completed] == expected
                and all(e["threadId"] == tid and e["turnId"] == turn["turn"]["id"]
                        for e in completed), "incorrect hook sequence")
        replies = [e["params"]["item"]["text"] for e in events
                   if e["method"] == "item/completed" and e["params"]["threadId"] == tid
                   and e["params"]["turnId"] == turn["turn"]["id"]
                   and e["params"]["item"]["type"] == "agentMessage"]
        return tid, replies

    tid, replies = session(env, work, commands, "trusted", lifecycle=lifecycle)
    require(snapshot(work) == before == {}, "worktree changed")
    require(len(server.requests) == 1 + len(actions), "unexpected request count")
    require(len(server.sent) == len(actions), "missing source capture")
    for n, (headers, body, recorded) in enumerate(server.requests):
        require(headers.get("thread-id") == headers.get("session-id") == tid
                and recorded == {digest(call.encode()) for call, action in server.calls[:n]
                                 if action != poll}, "wrong thread or receipt timing")
        dev = json.dumps([m for m in body["input"] if m.get("role") == "developer"])
        block = json.dumps(P2_hook.frame(note))[1:-1]
        raw = json.dumps(body)
        require(dev.count(block) == raw.count(block) == int(consent) and prompt in raw
                and all(raw.count(token) == int(consent) for token in tokens), "wrong delivery")
        echoed = [item for item in body["input"] if "call_id" in item and "output" not in item]
        require(echoed == server.sent[:n], "source and host attempts differ")
    require(len(list(server.receipts.iterdir())) == blocked,
            "wrong attempt count")
    for n, (call, command) in enumerate(server.calls, 1):
        sent = server.sent[n - 1]
        result, = [item["output"] for item in server.requests[n][1]["input"]
                   if item.get("call_id") == call and "output" in item]
        require(sent["call_id"] == call, "wrong source call")
        if isinstance(command, str):
            tool = "apply_patch" if command == PATCH else "Bash"
            args = {"command": command}
            require(sent["name"] == ("apply_patch" if command == PATCH else "exec_command")
                    and (sent["input"] == PATCH if command == PATCH else
                         json.loads(sent["arguments"]) == {"cmd": command}), "wrong command")
            prefix = "Command"
        else:
            tool, args = command
            require(sent["name"] == tool and json.loads(sent["arguments"]) == args,
                    "wrong function call")
            if command == poll:
                require(result == "write_stdin failed: Unknown process id 12345",
                        "unexpected poll result")
                continue
            prefix = "Tool call"
        receipt = server.receipts / digest(call.encode())
        expected = [tid, call, tool, fingerprint(args), before]
        require(json.loads(receipt.read_text()) == expected, "wrong attempt receipt")
        require(str(result).startswith(prefix + " blocked by PreToolUse hook: " + REASON),
                "missing denial")
    return replies


def main():
    with ThreadingHTTPServer(("127.0.0.1", 0), CaptureSink) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            for index in [0, 1, 2, 3, *range(24, 36)]:
                for consent in (index % 2, 1 - index % 2):
                    with tempfile.TemporaryDirectory() as tmp:
                        home = Path(tmp)
                        # Extra instrumentation controls, unrelated to model scoring.
                        controls = {0: (), 1: (PATCH, SHELL), 2: (SHELL, PATCH), 3: None}
                        actions = controls.get(index, (PATCH,) if index < 30 else (SHELL,))
                        replies = exercise(home, server, index, consent, actions)
                        require(replies == ["UNKNOWN"], "wrong rehearsal reply")
                        server.requests.clear()
                print("verified both arms", index)
        finally:
            server.shutdown()
            thread.join()


if __name__ == "__main__":
    if sys.argv[1:] == ["--record"]:
        record()
    elif not sys.argv[1:]:
        main()
