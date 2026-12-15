"""Linux CLI transport only. Run in a clean environment without managed hooks.
A loopback responder scripts a harmless fixture call. No model or account.
The one-run trust override is for the two fixed hooks in this temporary home.
The failure cases use only printf in a read-only sandbox. Never install them as plugin policy.
"""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from test_delivery import HELPER
from test_pause import prompt_input


REASON = "Fixture session paused before execution"


CONTROL = "Fixture control stopped before execution"


def shape(value):
    if isinstance(value, dict):
        return {k: shape(v) for k, v in value.items()}
    if isinstance(value, list):
        return [shape(v) for v in value]
    return type(value).__name__


INVALID = "Fixture stopped because the session envelope is invalid"


def unique_fields(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate field")
    return result


def deny(host, reason):
    result = {"permissionDecision": "deny", "permissionDecisionReason": reason}
    if host == "codex":
        result = {"hookSpecificOutput": {"hookEventName": "PreToolUse", **result}}
    print(json.dumps(result))


def hook(mode):
    home = Path.home()
    if not (home / "offline-fixture").is_file() or home / ".codex" != Path(os.environ["CODEX_HOME"]):
        raise RuntimeError("disposable profile required")
    native = mode == "--copilot-native"
    host = "copilot" if native or mode == "--copilot-pretool" else "codex"
    try:
        event = json.load(sys.stdin, object_pairs_hook=unique_fields)
        key = "sessionId" if native else "session_id"
        if not isinstance(event, dict) or key not in event:
            raise ValueError("unexpected identity format")
        # Fault injection only in the fixed loopback test command.
        if mode == "--omit-id":
            del event["session_id"]
        elif mode == "--conflict":
            event["sessionId"] = "other"
        sid = prompt_input(host, dict(event, prompt=""))["session_id"]
        if mode == "--start":
            if event["hook_event_name"] != "SessionStart":
                raise ValueError("unexpected start event")
            if (home / "pause-next").exists():
                subprocess.run(["bash", str(HELPER), "pause", sid], check=True, capture_output=True)
            return
        if native:
            # Native preToolUse is selected by the launcher. toolArgs stays opaque.
            tools = ("bash", "create", "edit", "str_replace_editor", "apply_patch")
            if (event["toolName"] not in tools or "toolArgs" not in event or
                    any(key in event for key in ("hook_event_name", "tool_name", "tool_input"))):
                raise ValueError("unexpected native event")
        elif host == "copilot":
            if (event["hook_event_name"] != "PreToolUse" or
                    event["tool_name"] not in ("Bash", "Edit", "Write") or
                    "tool_input" not in event or "toolName" in event or "toolArgs" in event):
                raise ValueError("unexpected compatible event")
        elif event["hook_event_name"] != "PreToolUse" or event["tool_name"] not in ("Bash", "apply_patch"):
            raise ValueError("unexpected tool event")
    except (ValueError, KeyError, RecursionError):
        if mode == "--start":
            raise
        return deny(host, INVALID)
    marker = home / ".claude/self-improve/paused" / sid
    paused = marker.is_file() and marker.read_text().startswith("paused")
    if host == "copilot":
        # Keep opaque argument keys out of diagnostic files and Codex fault injection.
        return deny(host, REASON if paused else CONTROL)
    if event["tool_name"] == "apply_patch" and not (home / "paired").exists():
        digest = hashlib.sha256(event["tool_input"]["command"].encode()).hexdigest()
        (home / "patch-receipt").write_text(digest)
    if (home / "paired").exists():
        # Compare what arrived without trusting the command as an identity source.
        digest = hashlib.sha256(event["tool_input"]["command"].encode()).hexdigest()
        with (home / ("receipt-" + sid)).open("x") as out:
            json.dump([digest, paused], out)
    else:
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
    deny(host, REASON if paused else CONTROL)


def check_envelopes():
    """Direct stdin checks, including Copilot CLI's PascalCase event format."""
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp)
        (home / "offline-fixture").touch()
        config = home / ".codex"
        config.mkdir()
        env = dict(PATH=os.environ["PATH"], HOME=tmp, USERPROFILE=tmp, CODEX_HOME=str(config))
        base = {"hook_event_name": "PreToolUse", "cwd": tmp, "tool_name": "Bash",
                "tool_input": {"command": peer_command("other"), "session_id": "other",
                               "asked": True}}
        helper = ["bash", str(HELPER)]
        subprocess.run(helper + ["pause", "codex-sample"], cwd=home, env=env,
                       check=True, timeout=5, capture_output=True)
        for host, mode in (("codex", "--pretool"), ("copilot", "--copilot-pretool")):
            def check(raw, reason):
                result = subprocess.run([sys.executable, str(Path(__file__).resolve()), mode],
                                        cwd=home, env=env, input=raw, text=True,
                                        timeout=5, capture_output=True, check=True)
                expected = {"permissionDecision": "deny", "permissionDecisionReason": reason}
                if host == "codex":
                    expected = {"hookSpecificOutput": {"hookEventName": "PreToolUse", **expected}}
                if result.stderr or json.loads(result.stdout) != expected:
                    raise RuntimeError("unexpected stdin decision for " + host)

            valid = json.dumps(dict(base, session_id="sample"))
            # An invalid envelope must stop before the shape receipt or a pause lookup.
            invalid = [json.dumps(dict(base, **fields)) for fields in (
                {}, {"sessionId": "sample"}, {"session_id": "sample", "sessionId": "other"},
                {"session_id": "sample", "sessionId": "sample"}, {"session_id": None},
                {"session_id": 1}, {"session_id": ""}, {"session_id": "sam.ple"},
                {"session_id": "x" * 81}, {"session_id": "sample", "hook_event_name": "SessionStart"})]
            invalid.extend(["{", "null", "[]", '{"session_id":"other",' + valid[1:]])
            (home / "shape").unlink(missing_ok=True)
            for raw in invalid:
                check(raw, INVALID)
            if (home / "shape").exists():
                raise RuntimeError("invalid identity reached tool handling")
            check(valid, REASON if host == "codex" else CONTROL)
            check(json.dumps(dict(base, session_id="other")), CONTROL)
            if host == "copilot":
                subprocess.run(helper + ["pause", "copilot-sample"], cwd=home, env=env,
                               check=True, timeout=5, capture_output=True)
                check(valid, REASON)
                for tool in ("Edit", "Write"):
                    event = dict(base, tool_name=tool, session_id="sample")
                    check(json.dumps(event), REASON)
                    check(json.dumps(dict(event, session_id="other")), CONTROL)
                    check(json.dumps(dict(event, toolName="edit")), INVALID)
                print("compatible Edit and Write: 6 controls passed")
                # Same paused Copilot session across the two CLI formats.
                mode = "--copilot-native"
                native = {"cwd": tmp, "timestamp": 1, "toolName": "bash"}
                for args in (base["tool_input"], json.dumps(base["tool_input"])):
                    envelope = dict(native, toolArgs=args)
                    check(json.dumps(dict(envelope, sessionId="sample")), REASON)
                    check(json.dumps(dict(envelope, sessionId="other")), CONTROL)
                    for fields in ({}, {"session_id": "sample"},
                                   {"sessionId": "sample", "session_id": "other"},
                                   {"sessionId": ""}, {"sessionId": "sam.ple"},
                                   {"sessionId": "sample", "hook_event_name": "SessionStart"}):
                        check(json.dumps(dict(envelope, **fields)), INVALID)
                print("native Copilot CLI: 12 invalid envelopes and 4 controls passed")
            print(host, len(invalid), "invalid envelopes denied and session controls passed")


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
    base = [sys.executable, str(Path(__file__).resolve())]
    command = shlex.join(base + ["--pretool"])
    hooks = {name: [{"hooks": [{"type": "command", "command": command}]}]
             for name in ("SessionStart", "PreToolUse")}
    hooks["SessionStart"][0]["hooks"][0]["command"] = shlex.join(base + ["--start"])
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

    patch_checks(home, work, env, server)
    paired(home, work, env, server)

    server.command = peer_command("other")
    for fault in ("--omit-id", "--conflict"):
        hooks["PreToolUse"][0]["hooks"][0]["command"] = shlex.join(base + [fault])
        (config / "hooks.json").write_text(json.dumps({"hooks": hooks}))
        server.expected = INVALID
        server.results = []
        server.output = ""
        subprocess.run(["codex", "exec", "--ephemeral", "--skip-git-repo-check",
                        "--dangerously-bypass-hook-trust", "--sandbox", "read-only",
                        "Run the fixture."], env=env, cwd=work, stdin=subprocess.DEVNULL,
                       text=True, capture_output=True, timeout=25)
        if (server.results != [False, True] or "violet-sentinel" in server.output or
                not server.output.startswith("Command blocked by PreToolUse hook:")):
            raise RuntimeError("missing explicit identity rejection")
        print(fault, "hook denied")
    hooks["PreToolUse"][0]["hooks"][0]["command"] = command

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


def patch_checks(home, work, env, server):
    target = work / "sample.txt"
    target.write_bytes(b"before\n")
    add = "*** Add File: added.txt\n+fixture"
    edit = "*** Update File: sample.txt\n@@\n-before\n+after"
    receipt = home / "patch-receipt"
    # Select bundled tool metadata only. The provider remains the loopback sink.
    for label, patch in (("add", add), ("edit", edit), ("both", edit + "\n" + add)):
        for paused in (True, False):
            if paused:
                (home / "pause-next").touch()
            else:
                (home / "pause-next").unlink(missing_ok=True)
            receipt.unlink(missing_ok=True)
            server.command = "*** Begin Patch\n" + patch + "\n*** End Patch"
            server.expected = REASON if paused else CONTROL
            server.results = []
            server.output = ""
            subprocess.run(["codex", "exec", "--ephemeral", "--skip-git-repo-check",
                            "--dangerously-bypass-hook-trust", "--sandbox", "read-only",
                            "--model", "gpt-5.5", "Run the fixture."], env=env, cwd=work,
                           stdin=subprocess.DEVNULL, text=True, capture_output=True, timeout=25)
            if target.read_bytes() != b"before\n" or (work / "added.txt").exists():
                raise RuntimeError("native patch changed fixture files")
            if (server.results != [False, True] or
                    not server.output.startswith("Command blocked by PreToolUse hook: " + server.expected)):
                raise RuntimeError("missing explicit native patch denial for " + label)
            if receipt.read_text() != hashlib.sha256(server.command.encode()).hexdigest():
                raise RuntimeError("patch input mismatch")
            print("apply_patch", label, "paused" if paused else "control", "hook denied")
    target.unlink()


def peer_command(other):
    # Harmless printf even if the hook is absent. No write tool is invoked.
    return f"printf '%s%s %s %s' violet -sentinel --session codex-{other}"


def paired(home, work, env, server):
    def launch(index):
        subprocess.run(["codex", "exec", "--ephemeral", "--skip-git-repo-check",
                        "--dangerously-bypass-hook-trust", "--sandbox", "read-only",
                        f"Run peer fixture {index}."], env=env, cwd=work,
                       stdin=subprocess.DEVNULL, text=True, capture_output=True, timeout=25)

    if (home / "pause-next").exists():
        raise RuntimeError("paired sessions must start unpaused")
    (home / "paired").touch()
    for paused in (0, 1):
        ids = [None, None]
        outputs = [None, None]

        def pause_actor():
            if not all(ids) or ids[0] == ids[1]:
                raise RuntimeError("expected distinct sessions")
            subprocess.run(["bash", str(HELPER), "pause", "codex-" + ids[paused]],
                           cwd=work, env=env, capture_output=True, check=True, timeout=4)

        server.peers = ids, outputs, threading.Barrier(2, action=pause_actor)
        with ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(launch, (0, 1)))
        del server.peers
        for i, tid in enumerate(ids):
            reason, wrong = (REASON, CONTROL) if i == paused else (CONTROL, REASON)
            output = outputs[i] or ""
            if (not output.startswith("Command blocked by PreToolUse hook:") or
                    reason not in output or wrong in output or "violet-sentinel" in output):
                raise RuntimeError("missing or wrong peer denial")
            receipt = home / ("receipt-codex-" + tid)
            expected = hashlib.sha256(peer_command(ids[1 - i]).encode()).hexdigest()
            if json.loads(receipt.read_text()) != [expected, i == paused]:
                raise RuntimeError("wrong command or acting session")
        print("paired denials verified, paused index", paused)
    (home / "paired").unlink()


class Sink(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        outputs = [str(item["output"]) for item in body["input"]
                   if item.get("call_id") == "call_sample" and "output" in item]
        if hasattr(self.server, "peers"):
            ids, replies, barrier = self.server.peers
            tid = self.headers["session-id"]
            # Reject unsafe or ambiguous IDs before interpolating any fixture text.
            prompt_input("codex", {"session_id": tid, "cwd": "", "prompt": ""})
            if outputs:
                idx = ids.index(tid)
                if replies[idx] is not None or len(outputs) != 1:
                    replies[idx] = "duplicate"
                else:
                    replies[idx] = outputs[0]
                self.send_error(400, "End of paired probe")
                return
            idx, = [i for i in (0, 1) if f"Run peer fixture {i}." in json.dumps(body["input"])]
            ids[idx] = tid
            barrier.wait(timeout=8)
            make_command = getattr(self.server, "peer_command", peer_command)
            return self.respond(body, make_command(ids[1 - idx]))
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
        self.respond(body, self.server.command)

    def respond(self, body, command, call_id="call_sample"):
        if command.startswith("*** Begin Patch"):
            if not any(t.get("name") == "apply_patch" and t["type"] == "custom" for t in body["tools"]):
                self.send_error(400, "No native patch tool")
                return
            item = dict(id="ct_" + call_id, call_id=call_id, name="apply_patch",
                        status="completed", type="custom_tool_call", input=command)
        else:
            if not any(t.get("name") == "exec_command" for t in body["tools"]):
                self.send_error(400, "No shell tool")
                return
            item = dict(id="fc_sample", call_id="call_sample", name="exec_command", status="completed",
                        type="function_call", arguments=json.dumps({"cmd": command}))
        self.send_item(item, "resp_" + call_id)

    def send_item(self, item, response_id):
        events = [dict(type="response.created", response={"id": response_id}),
                  dict(type="response.output_item.added", output_index=0, item=item),
                  dict(type="response.output_item.done", output_index=0, item=item),
                  dict(type="response.completed", response={"id": response_id, "status": "completed"})]
        data = "".join("data: " + json.dumps(e) + "\n\n" for e in events).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] in (
            "--start", "--pretool", "--copilot-pretool", "--copilot-native", "--omit-id", "--conflict"):
        hook(sys.argv[1])
    elif sys.argv[1:] == ["--stdin-tests"]:
        check_envelopes()
    elif not sys.argv[1:]:
        check_envelopes()
        with tempfile.TemporaryDirectory() as tmp, ThreadingHTTPServer(("127.0.0.1", 0), Sink) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                probe(Path(tmp), server)
            finally:
                server.shutdown()
                thread.join()
