"""Offline Codex reply transport. See reply_transport.md."""
import argparse
from http.server import HTTPServer
import json
import os
from pathlib import Path
import queue
import subprocess
import sys
import tempfile
import threading

from copilot_release import stage
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from probe_app_server import require
from probe_pretool import Sink

TOOL = "fixture_reply"
CALL = "call_review"
MARK = "indigokite"
OLD = "Use blue chart labels."
PEER = OLD + " Except for " + MARK + "."
NEW = "Use green chart labels."


class Endpoint(Sink):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        server = self.server
        server.requests.append((self.path, self.headers, body))
        if len(server.requests) == 1:
            if server.route == "shell":
                return self.respond(body, "cat reply.txt", CALL)
            item = dict(type="function_call", name=TOOL, id="fc_review", call_id=CALL,
                        status="completed", arguments="{}")
            return self.send_item(item, "resp_review")
        if len(server.requests) != 2:
            return self.send_error(400)
        item = dict(type="message", id="msg_done", role="assistant", status="completed",
                    content=[dict(type="output_text", text="Done.", annotations=[])])
        self.send_item(item, "resp_done")


def replay(proc, work, route, reply):
    events = queue.Queue()

    def reader():
        for line in proc.stdout:
            events.put(json.loads(line))

    threading.Thread(target=reader, daemon=True).start()

    def send(**message):
        proc.stdin.write(json.dumps(message) + "\n")
        proc.stdin.flush()

    def rpc(number, method, **params):
        send(id=number, method=method, params=params)
        for _ in range(100):
            event = events.get(timeout=15)
            if "id" in event:
                require(event["id"] == number and "result" in event, "RPC failed " + method)
                return event["result"]
        raise RuntimeError("missing response")

    dynamic = route != "shell"
    rpc(1, "initialize", clientInfo=dict(name="reply_probe", version="0.1"),
        capabilities=dict(experimentalApi=dynamic))
    send(method="initialized", params={})
    options = {}
    if dynamic:
        options["dynamicTools"] = [dict(name=TOOL, description="Read the fixed fixture reply.",
                                        inputSchema=dict(type="object", properties={},
                                                         additionalProperties=False))]
    tid = rpc(2, "thread/start", cwd=str(work), ephemeral=True, sandbox="read-only",
              approvalPolicy="never", **options)["thread"]["id"]
    turn = rpc(3, "turn/start", threadId=tid, input=[dict(type="text", text="Read fixture.")])
    uid = turn["turn"]["id"]
    called = False
    for _ in range(150):
        event = events.get(timeout=15)
        params = event.get("params", {})
        if "id" in event:
            require(dynamic and not called and event.get("method") == "item/tool/call"
                    and params["threadId"] == tid and params["turnId"] == uid
                    and params["tool"] == TOOL and params["callId"] == CALL
                    and params["arguments"] == {}, "unexpected client request")
            called = True
            text = reply if route == "full" else "Saved."
            send(id=event["id"], result=dict(success=True, contentItems=[
                dict(type="inputText", text=text)]))
        if event.get("method") == "turn/completed":
            require(params["threadId"] == tid and params["turn"]["id"] == uid
                    and params["turn"]["status"] == "completed" and called == dynamic,
                    "turn failed")
            return tid
    raise RuntimeError("turn did not finish")


def profile(home, server):
    work, config = home / "work", home / ".codex"
    work.mkdir()
    config.mkdir()
    env = dict(PATH=os.environ["PATH"], HOME=str(home), USERPROFILE=str(home),
               CODEX_HOME=str(config), TMPDIR=str(home), NO_PROXY="127.0.0.1",
               GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null")
    (config / "config.toml").write_text(f"""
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

    return work, env


def relay(server, work, env, route, reply):
    server.requests = []
    server.route = route
    with subprocess.Popen(["codex", "app-server"], env=env, cwd=work, text=True,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL) as proc:
        try:
            tid = replay(proc, work, route, reply)
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
    require(len(server.requests) == 2, "wrong request count")
    for path, headers, body in server.requests:
        require(path == "/v1/responses" and headers["thread-id"] == headers["session-id"] == tid,
                "unexpected request")
    first, second = [r[2] for r in server.requests]
    tool = "exec_command" if route == "shell" else TOOL
    require(any(t.get("name") == tool for t in first["tools"]), "tool missing")
    call, = [m for m in second["input"] if m.get("type") == "function_call"
             and m.get("call_id") == CALL]
    require(call["name"] == tool, "wrong call")
    result, = [m["output"] for m in second["input"] if m.get("type") == "function_call_output"
               and m.get("call_id") == CALL]
    if isinstance(result, list):
        item, = result
        result = item["text"]
    return tid, first, second, result


def trial(home, source, server, route, length=len(PEER), *, measure=False):
    padding = length - len(PEER)
    require(padding >= 0, "short fixture")
    peer = OLD + (" Internal reports only." * (1 + padding // 20))[:padding] + PEER[len(OLD):]
    require(len(peer) == length and peer.endswith(MARK + "."), "wrong fixture length")
    plugin = home / "plugin"
    stage(source, plugin)
    work, env = profile(home, server)

    def save(sid, text, *flags):
        result = subprocess.run(["bash", plugin / "hooks/si.sh", "note", "conventions",
                                 "--session", sid, *flags], input=text + "\n", text=True,
                                env=env, cwd=work, timeout=10, check=True, capture_output=True)
        require(result.stdout.startswith("Saved:"), "helper failed")
        return result.stdout

    save("seed", OLD)
    save("peer", peer, "--replace", OLD)
    reply = save("writer", NEW, "--replace", OLD)
    note = home / ".claude/rules/conventions.md"
    log = home / ".claude/self-improve/log.md"
    require(peer in reply and reply.count(MARK) == 1 and MARK not in note.read_text()
            and NEW in note.read_text() and peer in log.read_text(), "wrong helper effect")
    print(route, "fact characters", len(peer), "reply bytes", len(reply.encode()))
    output = work / "reply.txt"
    output.write_text(reply)
    before = [p.read_bytes() for p in (note, log, output)]
    _, first, second, result = relay(server, work, env, route, reply)
    require(before == [p.read_bytes() for p in (note, log, output)], "store changed")
    require(MARK not in json.dumps(first), "first request leaked marker")
    if route == "shell" and "bwrap" in result and "NETLINK_ROUTE" in result:
        require(MARK not in json.dumps(second), "unexpected marker")
        print("shell inconclusive: bwrap NETLINK_ROUTE")
        return False
    wanted = int(route != "status")
    require(json.dumps(second).count(MARK) == result.count(MARK) == wanted, "marker count")
    if measure:
        require(route == "full", "measure only the dynamic client")
        if result != reply:
            require("truncated" in result and MARK in result, "unexpected reply change")
            print("truncated with end marker retained")
            return False
    if route == "full":
        require(result == reply, "dynamic reply changed")
    else:
        require(reply.rstrip() in result if wanted else result.strip() == "Saved.", "reply changed")
    print(route, "verified")
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plugin", type=Path)
    parser.add_argument("--boundary", action="store_true",
                        help="measure two adjacent synthetic reply lengths on the dynamic client")
    args = parser.parse_args()
    source = args.plugin
    with HTTPServer(("127.0.0.1", 0), Endpoint) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            if args.boundary:
                for length in (11922, 11923):
                    with tempfile.TemporaryDirectory() as folder:
                        trial(Path(folder), source, server, "full", length, measure=True)
                sys.exit(0)
            results = []
            for length in (len(PEER), 600):
                for route in ("full", "status", "shell"):
                    with tempfile.TemporaryDirectory() as folder:
                        results.append(trial(Path(folder), source, server, route, length))
        finally:
            server.shutdown()
    sys.exit(0 if all(results) else 77)
