"""Run on Linux with codex app-server in a clean environment without managed hooks.
Only the exact synthetic command is approved in a temporary CODEX_HOME.
"""
from concurrent.futures import ThreadPoolExecutor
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
import time
from http.server import ThreadingHTTPServer

import probe_codex_cli as cli
import probe_pretool as guard
from test_write_pause import note_args


def require(ok, reason):
    if not ok:
        raise RuntimeError(reason)


class Sink(cli.Sink):
    def do_POST(self):
        if self.path != "/v1/responses" or not hasattr(self.server, "pair"):
            return super().do_POST()
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        # Neither response may finish until both requests are in flight.
        pair = self.server.pair
        try:
            self.server.requests.append((self.headers, body))
            pair.wait(timeout=8)
            pair.wait(timeout=20)
        except threading.BrokenBarrierError:
            pass
        self.send_error(400, "End of paired probe")


def session(env, work, command, trust, roots=(), pending=None, *,
            event_name="sessionStart", pause=False, sequence=None, turn_roots=(), inspect_only=False,
            launcher=None, lifecycle=None):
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
            expected = command if isinstance(command, dict) else {event_name: command}
            hooks = {h["eventName"]: h for h in entry["hooks"]}
            require(not entry["errors"] and len(entry["hooks"]) == len(expected)
                    and hooks.keys() == expected.keys(), "unexpected hook set")
            for name, hook in hooks.items():
                require(hook["handlerType"] == "command" and hook.get("async", False) is False and
                        not hook["isManaged"], "unexpected hook source or event")
                require(hook["command"] == expected[name] and hook["enabled"] and
                        hook["sourcePath"] == str(work.parent / ".codex/hooks.json") and
                        hook["trustStatus"] == trust, "unexpected hook")
            if inspect_only:
                return hooks if isinstance(command, dict) else hooks[event_name]
            if lifecycle:
                return lifecycle(send, until, notifications)
            if roots:
                tids = []
                for i, root in enumerate(roots):
                    send("thread/start", {"cwd": str(root), "ephemeral": True,
                                          "sandbox": "read-only", "approvalPolicy": "never"}, 3 + i)
                    tids.append(until("id", 3 + i)["result"]["thread"]["id"])
                for i, tid in enumerate(tids):
                    send("turn/start", {"threadId": tid, "input": [
                        {"type": "text", "text": f"Run peer fixture {i}."}]}, 5 + i)
                pending(tids)
                for _ in roots:
                    until("method", "turn/completed")
                return hook, tids, notifications
            if launcher:
                number = 2

                def rpc(method, params):
                    nonlocal number
                    number += 1
                    send(method, params, number)
                    return until("id", number)["result"]

                def submit(params):
                    notifications.clear()
                    turn = rpc("turn/start", params)["turn"]
                    done = until("method", "turn/completed")
                    require(done["params"]["turn"]["id"] == turn["id"], "wrong launcher completion")
                    return list(notifications)

                def start(directory):
                    result = rpc("thread/start", {"cwd": str(directory), "ephemeral": True,
                                                  "sandbox": "read-only", "approvalPolicy": "never"})
                    return BoundThread(work.parent, result["thread"]["id"], directory, submit)

                return launcher(start)

            send("thread/start", {"cwd": str(work), "ephemeral": True,
                                  "sandbox": "read-only", "approvalPolicy": "never"}, 3)
            tid = until("id", 3)["result"]["thread"]["id"]
            if sequence:
                for i, prompt in enumerate(sequence(tid, hook, notifications)):
                    notifications.clear()
                    params = {"threadId": tid, "input": [{"type": "text", "text": prompt}]}
                    if turn_roots:
                        params["cwd"] = str(turn_roots[i])
                    send("turn/start", params, 4 + i)
                    until("method", "turn/completed")
                return hook, tid, notifications
            if pause:
                result = subprocess.run(["bash", str(cli.HELPER), "pause", "codex-" + tid],
                                        cwd=work, env=env, capture_output=True, text=True,
                                        check=True, timeout=5)
                require("Saving paused" in result.stdout, "thread pause failed")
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
    def configure(cmd, event="SessionStart", timeout=None):
        handler = {"type": "command", "command": cmd}
        if timeout:
            handler["timeout"] = timeout
        (config / "hooks.json").write_text(json.dumps({"hooks": {
            event: [{"hooks": [handler]}]}}))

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

    def approve(hook):
        # Review only our own generated definition in the disposable home.
        with path.open("a") as out:
            out.write(f'\n[hooks.state.{json.dumps(hook["key"])}]\n')
            out.write(f'trusted_hash = {json.dumps(hook["currentHash"])}\n')

    approve(hook)
    check("trusted", command, warn=True)
    settings.write_text("deliver_codex: no\n")
    check("trusted", command)
    note.write_text(cli.MARKER + "\n")
    settings.write_text("deliver_codex: yes\n")
    check("trusted", command, deliver=True)
    paired(home, env, work, command, server, configure, approve)
    changed = "exec " + command
    configure(changed)
    modified = check("modified", changed)
    require(modified["currentHash"] != hook["currentHash"], "command hash unchanged")

    # Use bundled native tool metadata with the same loopback provider.
    path.write_text(path.read_text().replace('model = "fixture"', 'model = "gpt-5.5"'))
    server.RequestHandlerClass = guard.Sink
    server.command = ("*** Begin Patch\n*** Update File: sample.txt\n@@\n-before\n+after\n"
                      "*** Add File: added.txt\n+fixture\n*** End Patch")
    sample = work / "sample.txt"
    sample.write_bytes(b"before\n")
    receipt = home / "patch-receipt"
    command = shlex.join([sys.executable, str(Path(guard.__file__).resolve()), "--pretool"])

    def patch(trust, cmd, paused=True):
        configure(cmd, "PreToolUse")
        receipt.unlink(missing_ok=True)
        server.expected = guard.REASON if paused else guard.CONTROL
        server.results = []
        server.output = ""
        hook, tid, events = session(env, work, cmd, trust, event_name="preToolUse", pause=paused)
        require(tid and tid not in seen, "patch thread reused")
        seen.add(tid)
        ran = trust == "trusted"
        completed = [e["params"] for e in events if e["method"] == "hook/completed"]
        require(server.results == [False, ran] and server.output, "missing or wrong tool result")
        require(len(completed) == int(ran) and receipt.exists() == ran, "wrong patch execution")
        require(sample.read_bytes() == b"before\n" and not (work / "added.txt").exists(),
                "fixture files changed")
        if ran:
            event, = completed
            turn, = [e["params"] for e in events if e["method"] == "turn/completed"]
            run = event["run"]
            require(event["threadId"] == turn["threadId"] == tid and
                    event["turnId"] == turn["turn"]["id"] and
                    run["status"] == "blocked" and run["eventName"] == "preToolUse"
                    and run["sourcePath"] == hook["sourcePath"], "wrong patch completion")
            require(receipt.read_text() == hashlib.sha256(server.command.encode()).hexdigest(),
                    "wrong native patch payload")
            require(server.output.startswith("Command blocked by PreToolUse hook: " + server.expected),
                    "wrong patch denial")
        else:
            # Sandbox or verification failures do not establish hook enforcement.
            require(all(token not in server.output for token in
                        ("PreToolUse", guard.REASON, guard.CONTROL, guard.INVALID)),
                    "unexpected hook result")
        print("native patch", trust, "paused", paused, "hook denied", ran)
        return hook

    hook = patch("untrusted", command)
    approve(hook)
    patch("trusted", command)
    patch("trusted", command, paused=False)
    paired_patches(home, env, work, command, server)
    successive_calls(home, env, work, command, server)
    modified = patch("modified", "exec " + command)
    require(modified["currentHash"] != hook["currentHash"], "patch command hash unchanged")


class TurnSink(guard.Sink):
    """Finish each scripted turn normally. Prior results can remain in history."""
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        server = self.server
        call = server.call
        server.requests.append((self.headers.get("session-id"), self.headers.get("thread-id")))
        if len(server.requests) == 1:
            return self.respond(body, server.command, call)
        outputs = [item["output"] for item in body["input"]
                   if item.get("call_id") == call and "output" in item]
        prefix = "Command blocked by PreToolUse hook: " + server.expected
        denied = len(outputs) == 1 and str(outputs[0]).startswith(prefix)
        if not denied or not server.verify_call():
            return self.send_error(400, "Unexpected patch result")
        server.verified.append(call)
        if server.remaining:
            server.prepare(*server.remaining.pop(0))
            return self.respond(body, server.command, server.call)
        message = dict(type="message", id="msg_" + call, role="assistant", status="completed",
                       content=[dict(type="output_text", text="Done.", annotations=[])])
        self.send_item(message, "resp_done_" + call)


def successive_calls(home, env, work, command, server):
    def sequence(tid, hook, events):
        receipt = home / ("receipt-codex-" + tid)
        seen = set()
        # The first five turns isolate changes between turns. Then change
        # state after each denial, before returning the next tool call.
        steps = [[(None, False)], [("pause", True)], [(None, True)],
                 [("resume", False)], [("pause", True)],
                 [(None, True), ("resume", False), ("pause", True)],
                 [("resume", False), ("pause", True), ("resume", False)],
                 [(None, False, "shell"), ("pause", True), ("resume", False, "shell")],
                 [(None, False), ("pause", True, "shell"), ("resume", False)]]

        def prepare(call, action, paused, tool="patch"):
            if action:
                result = subprocess.run(["bash", str(cli.HELPER), action, "codex-" + tid],
                                        cwd=work, env=env, capture_output=True, text=True,
                                        check=True, timeout=5)
                require("Saving " + action + "d" in result.stdout, "state transition failed")
            receipt.unlink(missing_ok=True)
            server.call = call
            server.command = f"*** Begin Patch\n*** Add File: turn.txt\n+fixture {call}\n*** End Patch"
            if tool == "shell":
                server.command = f"printf '%s' {call}"
            server.expected = guard.REASON if paused else guard.CONTROL

        def verify_call():
            digest = hashlib.sha256(server.command.encode()).hexdigest()
            return (receipt.is_file() and
                    json.loads(receipt.read_text()) == [digest, server.expected == guard.REASON]
                    and not (work / "turn.txt").exists())

        server.prepare = prepare
        server.verify_call = verify_call
        for i, actions in enumerate(steps):
            calls = [f"call_turn_{i}_{j}" for j in range(len(actions))]
            server.remaining = [(call, *action) for call, action in zip(calls, actions)]
            server.requests = []
            server.verified = []
            prepare(*server.remaining.pop(0))
            yield f"Run fixture turn {i}."
            require(server.requests == [(tid, tid)] * (len(calls) + 1)
                    and server.verified == calls, "wrong current denial or receipt")
            completed = [e["params"] for e in events if e["method"] == "hook/completed"]
            turn, = [e["params"] for e in events if e["method"] == "turn/completed"]
            turn_id = turn["turn"]["id"]
            require(turn_id and turn_id not in seen and turn["turn"]["status"] == "completed"
                    and turn["threadId"] == tid and len(completed) == len(calls), "wrong turn")
            seen.add(turn_id)
            for event in completed:
                run = event["run"]
                require(event["threadId"] == tid and event["turnId"] == turn_id
                        and run["status"] == "blocked" and run["eventName"] == "preToolUse"
                        and run["sourcePath"] == hook["sourcePath"], "wrong successive hook event")
            print("tool turn", i, "verified denials", len(calls))

    original = server.command
    # Reuse exclusive session receipts for both Bash and native edits.
    (home / "paired").touch()
    server.RequestHandlerClass = TurnSink
    try:
        session(env, work, command, "trusted", event_name="preToolUse", sequence=sequence)
    finally:
        (home / "paired").unlink()
        del server.prepare, server.verify_call
        server.command = original
        server.RequestHandlerClass = guard.Sink


def peer_patch(other):
    # Embed the other session's ID as inert data in the proposed file.
    return ("*** Begin Patch\n*** Add File: peer.txt\n"
            f"+fixture --session codex-{other}\n*** End Patch")


def paired_patches(home, env, work, command, server):
    """Pause after both requests arrive but before either patch is returned."""
    (home / "patch-receipt").unlink(missing_ok=True)
    (home / "paired").touch()
    server.peer_command = peer_patch
    try:
        for paused in (0, 1):
            ids, replies = [None, None], [None, None]
            threads = []

            def pause_actor():
                require(ids == threads and len(set(ids)) == 2, "wrong pending patch sessions")
                result = subprocess.run(["bash", str(cli.HELPER), "pause", "codex-" + ids[paused]],
                                        cwd=work, env=env, capture_output=True, text=True,
                                        check=True, timeout=5)
                require("Saving paused" in result.stdout, "late thread pause failed")

            barrier = threading.Barrier(3, action=pause_actor)
            server.peers = ids, replies, barrier

            def pending(tids):
                threads.extend(tids)
                barrier.wait(timeout=8)

            hook, tids, events = session(env, work, command, "trusted", [work, work],
                                         pending, event_name="preToolUse")
            completed = [e["params"] for e in events if e["method"] == "hook/completed"]
            turns = [e["params"] for e in events if e["method"] == "turn/completed"]
            require(len(completed) == len(turns) == 2 and ids == tids, "missing patch completion")
            for i, tid in enumerate(tids):
                event, = [e for e in completed if e["threadId"] == tid]
                turn, = [t for t in turns if t["threadId"] == tid]
                run = event["run"]
                require(event["turnId"] == turn["turn"]["id"] and run["status"] == "blocked"
                        and run["eventName"] == "preToolUse" and run["sourcePath"] == hook["sourcePath"],
                        "wrong paired patch event")
                receipt = home / ("receipt-codex-" + tid)
                digest = hashlib.sha256(peer_patch(tids[1 - i]).encode()).hexdigest()
                require(json.loads(receipt.read_text()) == [digest, i == paused],
                        "wrong patch or acting session")
                reason = guard.REASON if i == paused else guard.CONTROL
                require((replies[i] or "").startswith("Command blocked by PreToolUse hook: " + reason),
                        "wrong paired denial")
            require(not (work / "peer.txt").exists(), "paired patch created a file")
            require(not (home / "patch-receipt").exists(), "unexpected shared receipt")
            print("paired native patches denied, late pause index", paused)
    finally:
        del server.peer_command
        if hasattr(server, "peers"):
            del server.peers
        (home / "paired").unlink()


def pause_pair(home, env, roots, tids, label):
    """Harness writes only. Bind helper calls to live thread IDs before replying."""
    args = [note_args("codex", {"session_id": tid, "cwd": str(root)})
            for root, tid in zip(roots, tids)]
    require(len(set(tids)) == 2, "expected distinct threads")
    rules = home / ".claude/rules/conventions.md"
    state = home / ".claude/self-improve"
    log = state / "log.md"

    def helper(i, *flags, line=""):
        return subprocess.run(["bash", str(cli.HELPER), *flags], cwd=roots[i], env=env,
                              input=line + "\n", text=True, capture_output=True,
                              check=True, timeout=4).stdout

    def snapshot():
        return (rules.read_bytes() if rules.exists() else b"", log.read_bytes())

    for paused in (0, 1):
        peer = 1 - paused
        sid = "codex-" + tids[paused]
        require("Saving paused" in helper(paused, "pause", sid), "pause failed")
        blocked = f"Fixture {label} {paused} uses red squares."
        allowed = f"Fixture {label} {peer} uses green circles."
        start = threading.Barrier(2)

        def write(i, line):
            start.wait(timeout=3)
            return helper(i, *args[i], line=line)

        with ThreadPoolExecutor(max_workers=2) as pool:
            denied = pool.submit(write, paused, blocked)
            saved = pool.submit(write, peer, allowed)
            require("saving is paused" in denied.result(), "paused thread saved")
            require("Saved:" in saved.result(), "peer could not save")
        after = snapshot()
        for data in after:
            require(allowed.encode() in data and blocked.encode() not in data,
                    "wrong note or log content")
        retry = helper(paused, *args[paused], line=blocked)
        require("saving is paused" in retry and snapshot() == after, "peer lifted pause")
        require("Saving resumed" in helper(paused, "resume", sid), "resume failed")
        resumed = f"Fixture {label} {paused} uses amber stars."
        require("Saved:" in helper(paused, *args[paused], line=resumed), "resume ineffective")
        for data in snapshot():
            require(resumed.encode() in data and allowed.encode() in data and
                    blocked.encode() not in data, "resume lost or replayed a note")
        require(not (state / "note.lock").exists(), "leftover helper lock")
    print("helper pause isolation passed in both directions", label)


class HistorySink(guard.Sink):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.requests.append((self.headers, body))
        key = str(len(self.server.requests))
        message = dict(type="message", id="msg_" + key, role="assistant", status="completed",
                       content=[dict(type="output_text", text="Done.", annotations=[])])
        self.send_item(message, "resp_history_" + key)


def approved_context(home, root):
    output = cli.session_output("codex", "SessionStart", home / ".claude/self-improve/settings.md",
                                lambda: cli.frame(cli.repo_fixture(home, str(root), home / "approved.json"),
                                                  repo=True))
    return output["hookSpecificOutput"]["additionalContext"]


class DispatchGate:
    """One disposable launcher, one shared gate. No cross-process guarantee."""
    def __init__(self, settings):
        self.settings = settings
        self.closed = threading.Event()
        self.active = threading.Lock()
        self.persisted = threading.Event()
        self.uncertain = False

    def dispatch(self, submit, params, wait=3):
        if self.closed.is_set() or not self.active.acquire(timeout=wait):
            return None
        try:
            # Admission point. A waiting sender must check again under the lock.
            if self.closed.is_set():
                return None
            try:
                return submit(params)
            except Exception:
                # The host may still be processing a turn after an RPC error.
                self.uncertain = True
                self.closed.set()
                raise
        finally:
            self.active.release()

    def opt_out(self, wait):
        # Stop admission immediately, even if draining an earlier RPC times out.
        self.closed.set()
        # This fixture owns the entire single-setting file.
        self.settings.write_bytes(b"deliver_codex: no\n")
        self.persisted.set()
        if not self.active.acquire(timeout=wait):
            return "pending"
        self.active.release()
        return "unknown" if self.uncertain else "drained"


def queued_dispatch(settings):
    """Prove a sender already waiting at opt-out rechecks after acquiring."""
    gate = DispatchGate(settings)
    original = settings.read_bytes()
    waiting = threading.Event()
    calls = []

    class ObservedLock:
        def __init__(self):
            self.lock = threading.Lock()

        def acquire(self, timeout):
            waiting.set()
            return self.lock.acquire(timeout=timeout)

        def release(self):
            self.lock.release()

    gate.active = ObservedLock()
    try:
        with ThreadPoolExecutor(max_workers=1) as pool:
            with gate.active.lock:
                queued = pool.submit(gate.dispatch, calls.append, "queued")
                require(waiting.wait(1), "sender did not queue")
                require(gate.opt_out(0) == "pending", "incorrect busy acknowledgement")
            queued.result(timeout=2)
        require(not calls and gate.opt_out(1) == "drained", "queued sender escaped opt-out")
        require(settings.read_bytes() == b"deliver_codex: no\n", "timeout lost opt-out")
        print("queued sender refused after opt-out")
    finally:
        settings.write_bytes(original)


class BoundThread:
    """One ephemeral thread. Never replay a refused prompt on another thread."""
    def __init__(self, home, tid, root, submit):
        self.home, self.tid, self.root, self.submit = home, tid, root, submit
        self.digest = self.current_digest()
        self.retired = not self.digest

    def current_digest(self):
        try:
            return hashlib.sha256(approved_context(self.home, self.root).encode()).hexdigest()
        except (OSError, ValueError, KeyError, TypeError, RecursionError, cli.Withheld,
                subprocess.TimeoutExpired):
            return None

    def turn(self, directory, prompt):
        if self.retired or directory != self.root or self.current_digest() != self.digest:
            self.retired = True
            return None
        return self.submit({"threadId": self.tid, "cwd": str(self.root),
                            "input": [{"type": "text", "text": prompt}]})


def boundary_hook():
    """Disposable launcher binds one ephemeral thread before its first turn."""
    home = Path.home()
    if not (home / "offline-fixture").is_file() or home / ".codex" != Path(os.environ["CODEX_HOME"]):
        raise RuntimeError("disposable profile required")
    blocked = {"decision": "block", "reason": "Start a fresh fixture thread."}
    try:
        event = json.load(sys.stdin, object_pairs_hook=guard.unique_fields)
        tid, root, digest = json.loads((home / "binding").read_text())
        fault = home / "prompt-fault"
        if fault.exists():
            (home / "fault-entered").touch()
            if fault.read_text() == "timeout":
                time.sleep(6)
                (home / "fault-finished").touch()
            sys.exit(1)
        if (event["hook_event_name"] != "UserPromptSubmit" or event["session_id"] != tid
                or event["cwd"] != root or str(Path.cwd()) != root):
            return blocked
        context = approved_context(home, root)
        if hashlib.sha256(context.encode()).hexdigest() != digest:
            return blocked
        sent = home / "sent"
        if sent.exists():
            return {} if sent.read_text() == tid else blocked
        sent.write_text(tid)
        return {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit",
                                       "additionalContext": context}}
    except (OSError, ValueError, KeyError, TypeError, RecursionError, cli.Withheld, subprocess.TimeoutExpired):
        return blocked


def prompt_boundary(home, env, command, server, configure, approve, roots):
    root, other = roots
    note = root / "CLAUDE.local.md"
    settings = home / ".claude/self-improve/settings.md"
    enabled = settings.read_bytes()
    original = note.read_bytes()
    context = cli.frame(original.decode(), repo=True)
    digest = hashlib.sha256(context.encode()).hexdigest()
    cmd = shlex.join([sys.executable, str(Path(__file__).resolve()), "--boundary"])
    configure(cmd, "UserPromptSubmit", timeout=2)
    approve(session(env, root, cmd, "untrusted", event_name="userPromptSubmit", inspect_only=True))
    server.RequestHandlerClass = HistorySink
    server.requests = []

    def sequence(tid, hook, events):
        (home / "binding").write_text(json.dumps([tid, str(root), digest]))
        for i, case in enumerate(("initial", "same", "switch", "return", "revoke", "changed")):
            if case == "revoke":
                settings.write_text("deliver_codex: no\n")
            if case == "changed":
                settings.write_bytes(enabled)
                note.write_bytes(original + b"update\n")
            before = len(server.requests)
            yield f"Boundary fixture {i}."
            hooks = [e["params"] for e in events if e["method"] == "hook/completed"]
            event, = hooks
            turn, = [e["params"] for e in events if e["method"] == "turn/completed"]
            allowed = case in ("initial", "same", "return")
            run = event["run"]
            require(event["threadId"] == turn["threadId"] == tid
                    and event["turnId"] == turn["turn"]["id"]
                    and run["sourcePath"] == hook["sourcePath"]
                    and run["eventName"] == "userPromptSubmit"
                    and run["status"] == ("completed" if allowed else "blocked"),
                    "wrong prompt hook outcome " + case)
            require(len(server.requests) == before + int(allowed), "wrong request count " + case)
            if allowed:
                headers, body = server.requests[-1]
                raw = json.dumps(body)
                require(headers.get("thread-id") == headers.get("session-id") == tid
                        and raw.count(json.dumps(context)[1:-1]) == 1
                        and f"Boundary fixture {i}." in raw and "Boundary fixture 2." not in raw,
                        "unexpected prompt history " + case)
            print("prompt boundary", case, "requests", int(allowed))

    def failure(tid, hook, events):
        (home / "binding").write_text(json.dumps([tid, str(root), digest]))
        (home / "sent").unlink(missing_ok=True)
        before = len(server.requests)
        yield "Initial fixture."
        require(len(server.requests) == before + 1, "missing initial request")
        initial = server.requests[-1][1]["input"]
        frame = json.dumps(context)[1:-1]
        message, = [m for m in initial if frame in json.dumps(m)]
        entered = home / "fault-entered"
        entered.unlink(missing_ok=True)
        (home / "prompt-fault").write_text(case)
        started = time.monotonic()
        yield f"Fixture {case}."
        elapsed = time.monotonic() - started
        event, = [e["params"] for e in events if e["method"] == "hook/completed"]
        turn, = [e["params"] for e in events if e["method"] == "turn/completed"]
        require(entered.exists() and event["threadId"] == turn["threadId"] == tid
                and event["turnId"] == turn["turn"]["id"]
                and event["run"]["eventName"] == "userPromptSubmit"
                and event["run"]["status"] == "failed", "fault did not trigger")
        if case == "timeout":
            require(elapsed >= 1.8 and not (home / "fault-finished").exists(),
                    "timeout did not interrupt fixture")
        # Characterize this build. Revisit the risk if failure starts blocking.
        require(len(server.requests) == before + 2, "review failed hook dispatch behavior")
        headers, body = server.requests[-1]
        raw = json.dumps(body)
        require(headers.get("thread-id") == headers.get("session-id") == tid
                and message in body["input"] and raw.count(frame) == 1
                and f"<cwd>{other}</cwd>" in raw and f"Fixture {case}." in raw,
                "review retained context after prompt failure")
        print("prompt failure", case, "retained context sent")

    try:
        session(env, root, cmd, "trusted", event_name="userPromptSubmit", sequence=sequence,
                turn_roots=[root, root, other, root, root, root])
        note.write_bytes(original)
        settings.write_bytes(enabled)
        for case in ("exit1", "timeout"):
            (home / "prompt-fault").unlink(missing_ok=True)
            session(env, root, cmd, "trusted", event_name="userPromptSubmit", sequence=failure,
                    turn_roots=[root, other])
        launcher_checks(home, env, cmd, server, roots)
    finally:
        (home / "prompt-fault").unlink(missing_ok=True)
        note.write_bytes(original)
        settings.write_bytes(enabled)
        server.RequestHandlerClass = Sink
        server.requests.clear()
        configure(command)


def launcher_checks(home, env, cmd, server, roots):
    root, other = roots
    fault = home / "prompt-fault"
    entered = home / "fault-entered"
    settings = home / ".claude/self-improve/settings.md"
    approvals = home / "approved.json"
    note = root / "CLAUDE.local.md"
    frame = json.dumps(approved_context(home, root))[1:-1]
    destination = json.dumps(approved_context(home, other))[1:-1]
    seen = set()

    def bind(start, directory):
        thread = start(directory)
        require(thread.tid and thread.tid not in seen, "reused launcher thread")
        seen.add(thread.tid)
        require(not thread.retired, "expected approved starting root")
        (home / "binding").write_text(json.dumps([thread.tid, str(directory), thread.digest]))
        (home / "sent").unlink(missing_ok=True)
        return thread

    def sent(thread, prompt, expected, status):
        before = len(server.requests)
        events = thread.turn(thread.root, prompt)
        require(events and len(server.requests) == before + 1, "missing launcher request")
        event, = [e["params"] for e in events if e["method"] == "hook/completed"]
        turn, = [e["params"] for e in events if e["method"] == "turn/completed"]
        headers, body = server.requests[-1]
        raw = json.dumps(body)
        require(event["run"]["status"] == status and event["turnId"] == turn["turn"]["id"]
                and headers.get("thread-id") == event["threadId"] == turn["threadId"] == thread.tid
                and f"<cwd>{thread.root}</cwd>" in raw and prompt in raw, "wrong launcher turn")
        for block in (frame, destination):
            require(raw.count(block) == int(block == expected), "wrong launcher context")
        if thread.root == other:
            require("Origin fixture" not in raw and "Refused fixture" not in raw,
                    "replayed previous prompt")

    def exercise(start):
        originals = {p: p.read_bytes() for p in (settings, approvals, note)}
        changed = b"Changed fixture\n"
        updated = json.loads(originals[approvals])
        updated[str(root)] = hashlib.sha256(changed).hexdigest()
        cases = [(other, {}), (root, {settings: b"deliver_codex: no\n"}),
                 (root, {approvals: b"{}"}), (root, {note: changed}),
                 (root, {note: changed, approvals: json.dumps(updated).encode()})]
        for mode in ("exit1", "timeout"):
            for directory, edits in cases:
                fault.unlink(missing_ok=True)
                thread = bind(start, root)
                sent(thread, "Origin fixture one.", frame, "completed")
                sent(thread, "Origin fixture two.", frame, "completed")
                entered.unlink(missing_ok=True)
                fault.write_text(mode)
                before = len(server.requests)
                try:
                    for path, data in edits.items():
                        path.write_bytes(data)
                    require(thread.turn(directory, "Refused fixture.") is None,
                            "launcher dispatched stale context")
                finally:
                    for path in edits:
                        path.write_bytes(originals[path])
                require(thread.turn(root, "Refused fixture retry.") is None
                        and len(server.requests) == before and not entered.exists(), "retired thread reused")
            sent(bind(start, other), "Destination fixture.", None, "failed")
            require(entered.exists(), "fresh hook fault missing")
            fault.unlink()
            sent(bind(start, other), "Destination control.", destination, "completed")
            print("launcher", mode, "five refusals, fresh fault and healthy control passed")

    def coordinated(start):
        queued_dispatch(settings)
        enabled = settings.read_bytes()
        for mode in ("healthy", "exit1", "timeout"):
            for order in ("opt-out first", "admitted first", "drain timeout"):
                fault.unlink(missing_ok=True)
                thread = bind(start, root)
                sent(thread, "Origin fixture before coordination.", frame, "completed")
                entered.unlink(missing_ok=True)
                if mode != "healthy":
                    fault.write_text(mode)
                gate = DispatchGate(settings)
                submit = thread.submit
                before = len(server.requests)
                reached, release = threading.Event(), threading.Event()

                def held(params):
                    reached.set()
                    require(release.wait(5), "fixture release missing")
                    return submit(params)

                def dispatch(params):
                    if order == "opt-out first":
                        # Same interval as the independent writer control below.
                        reached.set()
                        require(release.wait(5), "admission release missing")
                        return gate.dispatch(submit, params)
                    return gate.dispatch(held, params)

                thread.submit = dispatch
                try:
                    with ThreadPoolExecutor(max_workers=3) as pool:
                        attempt = pool.submit(thread.turn, root, "Coordinated fixture.")
                        try:
                            require(reached.wait(5), "sender did not reach barrier")
                            if order == "opt-out first":
                                require(gate.opt_out(1) == "drained", "unexpected active turn")
                            else:
                                require(gate.dispatch(submit, {}, wait=0.02) is None,
                                        "busy sender did not time out")
                                drained = pool.submit(gate.opt_out, 0.05 if order == "drain timeout" else 8)
                                require(gate.persisted.wait(2) and gate.closed.is_set(),
                                        "opt-out was not persisted")
                                if order == "drain timeout":
                                    require(drained.result(timeout=2) == "pending", "false drain claim")
                                else:
                                    require(not drained.done(), "acknowledged while active")
                                require(gate.dispatch(submit, {}, wait=0) is None,
                                        "accepted after opt-out")
                        finally:
                            release.set()
                        events = attempt.result(timeout=10)
                        if order == "admitted first":
                            require(drained.result(timeout=2) == "drained", "drain did not finish")
                    require(settings.read_bytes() == b"deliver_codex: no\n", "lost opt-out")
                    failed = mode != "healthy"
                    admitted = order != "opt-out first"
                    if admitted:
                        event, = [e["params"] for e in events if e["method"] == "hook/completed"]
                        require(event["threadId"] == thread.tid and
                                event["run"]["status"] == ("failed" if failed else "blocked"),
                                "wrong admitted hook status")
                    else:
                        require(events is None and not entered.exists(), "revoked turn submitted")
                    count = int(admitted and failed)
                    require(len(server.requests) == before + count, "unexpected coordinated request")
                    if count:
                        headers, body = server.requests[-1]
                        raw = json.dumps(body)
                        require(headers.get("thread-id") == thread.tid and raw.count(frame) == 1
                                and "Coordinated fixture." in raw, "wrong admitted request")
                    require(gate.opt_out(1) == "drained" and thread.turn(root, "Retry.") is None
                            and len(server.requests) == before + count, "opt-out retry dispatched")
                    print("coordinated", mode, order, "requests", count)
                finally:
                    settings.write_bytes(enabled)
                    fault.unlink(missing_ok=True)

        # Discard a real completion to simulate losing the RPC reply. Only
        # the loopback observer knows whether the host sent the request.
        thread = bind(start, root)
        sent(thread, "Origin fixture before lost reply.", frame, "completed")
        gate = DispatchGate(settings)
        submit = thread.submit

        def lose_reply(params):
            submit(params)
            raise TimeoutError("synthetic lost reply")

        thread.submit = lambda params: gate.dispatch(lose_reply, params)
        before = len(server.requests)
        try:
            try:
                thread.turn(root, "Lost reply fixture.")
            except TimeoutError as error:
                require(str(error) == "synthetic lost reply", "unexpected timeout")
            else:
                raise RuntimeError("lost reply was ignored")
            require(thread.turn(root, "Do not replay.") is None, "uncertain turn replayed")
            require(gate.opt_out(1) == "unknown" and settings.read_bytes() == b"deliver_codex: no\n",
                    "lost reply reported as drained")
            require(len(server.requests) == before + 1 and
                    "Lost reply fixture." in json.dumps(server.requests[-1][1]), "missing lost reply control")
            print("lost reply recorded as unknown, retry refused")
        finally:
            settings.write_bytes(enabled)

    def late_opt_out(start):
        enabled = settings.read_bytes()
        # Deterministic ordering only. Wrap the fixture's RPC sender so
        # the file changes after validation but before the turn is sent.
        for mode in ("healthy", "exit1", "timeout"):
            fault.unlink(missing_ok=True)
            thread = bind(start, root)
            sent(thread, "Origin fixture before opt-out.", frame, "completed")
            submit = thread.submit

            def revoke_then_submit(params):
                settings.write_text("deliver_codex: no\n")
                return submit(params)

            thread.submit = revoke_then_submit
            if mode != "healthy":
                fault.write_text(mode)
            before = len(server.requests)
            try:
                events = thread.turn(root, "Late opt-out fixture.")
                require(settings.read_bytes() == b"deliver_codex: no\n", "opt-out not injected")
                event, = [e["params"] for e in events if e["method"] == "hook/completed"]
                turn, = [e["params"] for e in events if e["method"] == "turn/completed"]
                failed = mode != "healthy"
                require(event["threadId"] == turn["threadId"] == thread.tid
                        and event["turnId"] == turn["turn"]["id"]
                        and event["run"]["status"] == ("failed" if failed else "blocked"),
                        "unexpected late opt-out hook")
                require(len(server.requests) == before + int(failed),
                        "review late opt-out dispatch on this build")
                if failed:
                    headers, body = server.requests[-1]
                    raw = json.dumps(body)
                    require(headers.get("thread-id") == thread.tid and raw.count(frame) == 1
                            and "Late opt-out fixture." in raw, "review late opt-out context")
                require(thread.turn(root, "Retry after opt-out.") is None
                        and len(server.requests) == before + int(failed), "opt-out retry sent")
                print("late opt-out", mode, "retained frame sent", failed)
            finally:
                settings.write_bytes(enabled)
                fault.unlink(missing_ok=True)

    fault.unlink(missing_ok=True)
    session(env, root, cmd, "trusted", event_name="userPromptSubmit", launcher=exercise)
    session(env, root, cmd, "trusted", event_name="userPromptSubmit", launcher=late_opt_out)
    session(env, root, cmd, "trusted", event_name="userPromptSubmit", launcher=coordinated)


def history(home, env, command, server, roots, markers):
    version = subprocess.check_output(["codex", "--version"], env=env, cwd=home,
                                      stderr=subprocess.DEVNULL, text=True).strip()
    expects_id = version != "codex-cli 0.139.0"
    receipt = home / "ran"
    server.requests = []
    server.RequestHandlerClass = HistorySink

    settings = home / ".claude/self-improve/settings.md"
    enabled = settings.read_bytes()
    seen = set()

    def run(route, revoke=False):
        def sequence(tid, hook, events):
            require(tid and tid not in seen, "history thread reused")
            seen.add(tid)
            previous = None
            for i, target in enumerate(route):
                receipt.unlink(missing_ok=True)
                if revoke and i:
                    settings.write_text("deliver_codex: no\n")
                before = len(server.requests)
                prompt = f"Check fixture {i}."
                yield prompt
                require(len(server.requests) == before + 1, "unexpected history request count")
                headers, body = server.requests[-1]
                require(headers.get("thread-id") == headers.get("session-id") == tid,
                        "wrong history request identity")
                turn, = [e["params"] for e in events if e["method"] == "turn/completed"]
                require(turn["threadId"] == tid and turn["turn"]["status"] == "completed",
                        "history turn failed")
                hooks = [e["params"] for e in events if e["method"] == "hook/completed"]
                if i == 0:
                    event, = hooks
                    require(event["threadId"] == tid and event["turnId"] == turn["turn"]["id"]
                            and event["run"]["eventName"] == "sessionStart"
                            and event["run"]["status"] == "completed"
                            and receipt.read_text() == hashlib.sha256(tid.encode()).hexdigest(),
                            "missing startup receipt")
                else:
                    require(not hooks and not receipt.exists(), "hook ran again on cwd switch")
                messages = body["input"]
                user = [json.dumps(m) for m in messages if m.get("role") == "user"]
                cwd = [m for m in user if "<cwd>" in m]
                require(f"<cwd>{roots[target]}</cwd>" in cwd[-1] and prompt in user[-1],
                        "wrong effective cwd or prompt")
                raw = json.dumps(body)
                source = route[0]
                require(markers[1 - source] not in raw and cli.MARKER not in raw,
                        "unexpected repo or personal context")
                if settings.read_bytes() != enabled and not i:
                    require(not any(marker in raw for marker in markers), "revoked fresh context")
                    continue
                require(raw.count(markers[source]) == 1, "review history behavior on this build")
                note, = [m for m in messages if markers[source] in json.dumps(m)]
                require(note.get("role") == "developer", "wrong context role")
                require(bool(note.get("id")) if expects_id else "id" not in note,
                        "unexpected context ID shape")
                if i:
                    require(note == previous, "context changed across turns")
                previous = note

        session(env, roots[route[0]], command, "trusted", sequence=sequence,
                turn_roots=[roots[index] for index in route])

    try:
        for origin in (0, 1):
            target = 1 - origin
            for revoke in (False, True):
                run([origin, target], revoke)
                run([target])
                settings.write_bytes(enabled)
                print("history retained after switch", origin, "revoked", revoke, "fresh isolated")
    finally:
        settings.write_bytes(enabled)
        server.requests.clear()
        server.RequestHandlerClass = Sink


def paired(home, env, work, command, server, configure, approve):
    roots = [home / "garden", home / "garden tools"]
    markers = ["Fixture roses use green labels.", "Fixture lilies use blue labels."]
    env = dict(env, GIT_CONFIG_NOSYSTEM="1")
    notes = [root / "CLAUDE.local.md" for root in roots]
    for root, line in zip(roots, markers):
        subprocess.run(["git", "init", "-q", str(root)], env=env, cwd=work, check=True)
        subprocess.run(["bash", str(cli.HELPER), "note", "repo", "--session", "sample",
                        "--dir", str(root)], cwd=root, env=env, input=line + "\n",
                       text=True, capture_output=True, check=True, timeout=10)
    manifest = {str(root): hashlib.sha256(note.read_bytes()).hexdigest()
                for root, note in zip(roots, notes)}
    (home / "approved.json").write_text(json.dumps(manifest))
    original = [note.read_bytes() for note in notes]
    history(home, env, command, server, roots, markers)
    prompt_boundary(home, env, command, server, configure, approve, roots)
    seen = set()
    for tracked in (False, True):
        if tracked:
            subprocess.run(["git", "add", "-f", "--", notes[0].name], cwd=roots[0],
                           env=env, check=True)
        order = [1, 0] if tracked else [0, 1]
        server.pair = threading.Barrier(3)
        server.requests = []
        ordered = [roots[i] for i in order]

        def pending(tids):
            server.pair.wait(timeout=8)
            try:
                require({h.get("session-id") for h, _ in server.requests} == set(tids),
                        "pending session mismatch")
                pause_pair(home, env, ordered, tids, "tracked" if tracked else "local")
            finally:
                server.pair.wait(timeout=20)

        try:
            hook, tids, events = session(env, work, command, "trusted", ordered, pending)
        finally:
            del server.pair
        require(len(set(tids)) == 2 and not seen.intersection(tids), "reused thread")
        seen.update(tids)
        require(len(server.requests) == 2, "requests did not overlap")
        completed = [e["params"] for e in events if e["method"] == "hook/completed"]
        turns = [e["params"] for e in events if e["method"] == "turn/completed"]
        require(len(completed) == len(turns) == 2, "missing or extra completion")
        for position, tid in enumerate(tids):
            index = order[position]
            withheld = tracked and index == 0
            event, = [e for e in completed if e["threadId"] == tid]
            turn, = [t for t in turns if t["threadId"] == tid]
            run = event["run"]
            require(event["turnId"] == turn["turn"]["id"] and run["status"] == "completed"
                    and run["eventName"] == "sessionStart" and run["sourcePath"] == hook["sourcePath"],
                    "wrong hook or turn")
            entries = run["entries"]
            if withheld:
                require(entries == [{"kind": "warning", "text": cli.TRACKED}],
                        "missing tracked warning")
            else:
                require([item["kind"] for item in entries] == ["context"], "unexpected warning")
            (headers, body), = [(h, b) for h, b in server.requests if h.get("thread-id") == tid]
            raw = json.dumps(body)
            developer = json.dumps([m for m in body["input"] if m.get("role") == "developer"])
            require(headers.get("session-id") == tid and f"Run peer fixture {position}." in raw,
                    "request identity mismatch")
            require(cli.TRACKED not in raw and cli.MARKER not in raw, "warning or personal note leaked")
            for j, marker in enumerate(markers):
                count = int(j == index and not withheld)
                require(raw.count(marker) == developer.count(marker) == count, "wrong repo context")
                if not count:
                    require(marker not in json.dumps(event), "foreign note in completion")
            if withheld:
                require(cli.RULES.splitlines()[0] not in raw, "unexpected rules")
            else:
                block = json.dumps(cli.frame(original[index].decode()))[1:-1]
                require(developer.count(block) == 1, "incomplete context")
        require(original == [note.read_bytes() for note in notes], "repository notes changed")
        print("overlapping requests", len(tids), "tracked warnings", int(tracked))


if __name__ == "__main__":
    if sys.argv[1:] == ["--boundary"]:
        print(json.dumps(boundary_hook()))
        sys.exit(0)
    with tempfile.TemporaryDirectory() as tmp, ThreadingHTTPServer(("127.0.0.1", 0), Sink) as sink:
        thread = threading.Thread(target=sink.serve_forever, daemon=True)
        thread.start()
        try:
            probe(Path(tmp), sink)
        finally:
            sink.shutdown()
            thread.join()
