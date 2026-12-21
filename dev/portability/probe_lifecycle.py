"""Offline Codex app-server history probe. Clean Linux without managed hooks only."""
from http.server import ThreadingHTTPServer
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import threading

from probe_app_server import require, session
from probe_pretool import Sink
import probe_codex_cli as cli


class LifecycleSink(Sink):
    """First call during manual compaction receives the scripted summary."""
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.requests.append((self.headers, body))
        key = str(len(self.server.requests))
        text = self.server.reply
        self.server.reply = "Done."
        message = dict(type="message", id="msg_" + key, role="assistant", status="completed",
                       content=[dict(type="output_text", text=text, annotations=[])])
        self.send_item(message, "resp_fixture_" + key)


def hook():
    home = Path.home()
    if not (home / "offline-fixture").is_file() or home / ".codex" != Path(os.environ["CODEX_HOME"]):
        raise RuntimeError("disposable profile required")
    event = json.load(sys.stdin)
    require(event["hook_event_name"] == "SessionStart", "unexpected hook")
    source = event["source"]
    output = cli.session_output("codex", "SessionStart", home / "settings.md",
                                lambda: cli.frame((home / ".claude/rules/violetchartfixture.md").read_text()))
    with (home / "receipts").open("a") as log:
        log.write(json.dumps([source, event["session_id"], bool(output)]) + "\n")
    print(json.dumps(output))


def probe(home, server, startup_only, clear=False):
    config, work = home / ".codex", home / "empty"
    config.mkdir()
    work.mkdir()
    (home / "offline-fixture").touch()
    env = dict(HOME=str(home), USERPROFILE=str(home), PATH=os.environ["PATH"],
               CODEX_HOME=str(config), TMPDIR=str(home), NO_PROXY="127.0.0.1")
    version = subprocess.check_output(["codex", "--version"], env=env, cwd=work,
                                      stderr=subprocess.DEVNULL, text=True).strip()
    print(version)
    fork_starts = version == "codex-cli 0.139.0"
    settings = home / "settings.md"
    settings.write_text("deliver_codex: yes\n")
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
    command = shlex.join([sys.executable, str(Path(__file__).resolve()), "--hook"])
    handler = {"type": "command", "command": command}
    group = {"hooks": [handler]}
    if startup_only:
        group["matcher"] = "^(startup|clear)$" if clear else "startup"
    (config / "hooks.json").write_text(json.dumps({"hooks": {"SessionStart": [group]}}))
    entry = session(env, work, command, "untrusted", inspect_only=True)
    with path.open("a") as out:
        out.write(f'\n[hooks.state.{json.dumps(entry["key"])}]\n')
        out.write(f'trusted_hash = {json.dumps(entry["currentHash"])}\n')
    server.requests = []
    receipt = home / "receipts"
    receipt.touch()

    def change(line, *flags):
        subprocess.run(["bash", str(cli.HELPER), "note", "violetchartfixture", "--session", "sample",
                        *flags], cwd=work, env=env, input=line + "\n", text=True,
                       capture_output=True, check=True, timeout=6)

    if clear:
        return clear_chat(home, work, path, env, settings, receipt, server, change)

    seen = set()
    enabled = True
    frames = []

    def run(stage, counts, tid=None, summary=None, copied=False, fork=False):
        compact = summary is not None
        server.reply = summary if compact else "Done."
        def lifecycle(send, until, events):
            params = {"cwd": str(work), "sandbox": "read-only", "approvalPolicy": "never"}
            if tid:
                params["threadId"] = tid
            method = "thread/fork" if fork else ("thread/resume" if tid else "thread/start")
            send(method, params, 3)
            current = until("id", 3)["result"]["thread"]["id"]
            require(current and (not tid or (current != tid if fork else current == tid)), "wrong thread")
            if compact:
                send("thread/compact/start", {"threadId": current}, 4)
                until("method", "turn/completed")
            send("turn/start", {"threadId": current, "input": [
                {"type": "text", "text": "Return the word ready."}]}, 5)
            until("method", "turn/completed")
            turns = [e["params"] for e in events if e["method"] == "turn/completed"]
            require(len(turns) == 1 + int(compact) and all(
                t["threadId"] == current and t["turn"]["status"] == "completed" for t in turns),
                "incomplete turn at " + stage)
            if compact:
                require(any(e["method"] == "item/completed" and
                            e["params"]["item"]["type"] == "contextCompaction" for e in events),
                        "missing compaction item")
            return current

        before = len(server.requests)
        receipt.write_text("")
        current = session(env, work, command, "trusted", lifecycle=lifecycle)
        if not tid or fork:
            require(current not in seen, "fresh thread reused")
            seen.add(current)
        sources = ["fork" if fork else ("resume" if tid else "startup")]
        if compact:
            sources.append("compact")
        if fork and fork_starts:
            sources = ["startup"]
        elif startup_only and tid:
            sources = []
        observed = [json.loads(line) for line in receipt.read_text().splitlines()]
        require(observed == [[source, current, enabled] for source in sources],
                "unexpected hook receipt at " + stage)
        requests = server.requests[before:]
        require(len(requests) == len(counts) == 1 + int(compact), "wrong request count")
        for index, ((headers, body), expected) in enumerate(zip(requests, counts)):
            require(headers.get("thread-id") == headers.get("session-id") == current,
                    "request thread mismatch")
            raw = json.dumps(body)
            developer = json.dumps([m for m in body["input"] if m.get("role") == "developer"])
            for j, marker in enumerate((cli.MARKER, cli.CORRECTED)):
                count = expected[j]
                require(developer.count(marker) == count and
                        (not count or developer.count(frames[j]) == count),
                        "wrong developer frame at " + stage)
                extra = int(copied and index == 1 and j == 0)
                require(raw.count(marker) == count + extra, "unexpected history at " + stage)
            if compact and index == 1:
                require(summary in raw and summary not in developer, "wrong scripted summary")
        print(stage, sources, counts, "summary copy", copied)
        return current

    note = home / ".claude/rules/violetchartfixture.md"
    change(cli.MARKER)
    frames.append(json.dumps(cli.frame(note.read_text()))[1:-1])
    original = (1, 0)
    empty = (0, 0)
    first = run("initial", [original])
    change(cli.CORRECTED, "--replace", cli.MARKER)
    frames.append(json.dumps(cli.frame(note.read_text()))[1:-1])
    run("fresh correction", [(0, 1)])
    run("fork", [original if startup_only and not fork_starts else (1, 1)], first, fork=True)
    run("resume", [original if startup_only else (1, 1)], first)
    repeated = original if startup_only else (1, 2)
    run("repeat", [repeated], first)
    after = empty if startup_only else (0, 2)
    run("compact", [repeated, after], first, "Neutral fixture summary.")
    # Independent thread for revocation, with the original note restored.
    change(cli.MARKER, "--replace", cli.CORRECTED)
    second = run("before opt-out", [original])
    enabled = False
    settings.write_text("deliver_codex: no\n")
    run("revoked fork", [original], second, fork=True)
    run("revoked resume", [original], second)
    # Deliberately copy a synthetic fact. This tests transport, not what a model would summarize.
    run("revoked compact", [original, empty], second, "Summary copy " + cli.MARKER, copied=True)
    run("revoked fresh", [empty])


def clear_chat(home, work, path, env, settings, receipt, server, change):
    """Optional pexpect terminal test. No daemon or real model provider."""
    import pexpect
    import time

    (home / "tmp").mkdir()
    env.update(TMPDIR=str(home / "tmp"), TERM="xterm-256color", LANG="C.UTF-8")
    with path.open("a") as out:
        out.write(f'\n[projects.{json.dumps(str(work))}]\ntrust_level="trusted"\n')
    server.reply = "Done."
    change(cli.MARKER)
    note = home / ".claude/rules/violetchartfixture.md"
    child = pexpect.spawn("codex", ["--no-daemon", "--no-alt-screen", "--sandbox", "read-only"],
                          env=env, cwd=str(work), dimensions=(36, 120),
                          encoding="utf8", codec_errors="replace")

    def wait(state):
        end = time.monotonic() + 12
        while time.monotonic() < end:
            match = child.expect_exact(["\x1b[6n", f"state={state}:app=codex", pexpect.TIMEOUT,
                                        pexpect.EOF], timeout=1)
            if match == 0:
                child.send("\x1b[1;1R")
            elif match == 1:
                return
            elif match == 3:
                break
        raise RuntimeError("terminal did not reach " + state)

    def enter(text, state):
        child.send("\x1b[200~" + text + "\x1b[201~")
        time.sleep(0.5)  # Finish bracketed paste before submitting.
        child.send("\r")
        wait(state)

    prompts = ("Origin fixture.", "Corrected fixture.", "Revoked fixture.")
    frames = []
    try:
        wait("idle")
        for i, prompt in enumerate(prompts):
            if i == 1:
                change(cli.CORRECTED, "--replace", cli.MARKER)
            if i == 2:
                settings.write_text("deliver_codex: no\n")
            if i:
                enter("/clear", "idle")
            frames.append(cli.frame(note.read_text()))
            enter(prompt, "done")
            deadline = time.monotonic() + 5
            while len(server.requests) < 2 * (i + 1) and time.monotonic() < deadline:
                time.sleep(0.05)
            require(len(server.requests) == 2 * (i + 1), "review terminal request count")
    finally:
        child.close(force=True)
    records = [json.loads(line) for line in receipt.read_text().splitlines()]
    require([(r[0], r[2]) for r in records] == [("startup", True), ("clear", True),
                                               ("clear", False)], "wrong clear receipts")
    ids = [r[1] for r in records]
    require(len(set(ids)) == 3, "clear reused a thread")
    primary, auxiliary = [], []
    for headers, body in server.requests:
        raw = json.dumps(body)
        matches = [i for i, prompt in enumerate(prompts) if prompt in raw]
        require(len(matches) == 1, "mixed or missing prompt history")
        index, = matches
        tid = headers.get("thread-id")
        if tid in ids:
            require(tid == ids[index] == headers.get("session-id"), "wrong clear thread")
            primary.append(index)
        else:
            auxiliary.append(index)
        developer = json.dumps([m for m in body["input"] if m.get("role") == "developer"])
        for j, marker in enumerate((cli.MARKER, cli.CORRECTED)):
            count = int(tid in ids and index == j)
            require(raw.count(marker) == count and developer.count(json.dumps(frames[j])[1:-1]) == count,
                    "stale or missing note after clear")
    require(sorted(primary) == sorted(auxiliary) == [0, 1, 2], "missing or duplicate primary request")
    print("clear verified", len(primary), "primary and", len(server.requests) - 3, "auxiliary requests")


if __name__ == "__main__":
    if sys.argv[1:] == ["--hook"]:
        hook()
    elif sys.argv[1:] in ([], ["--clear"]):
        clear = bool(sys.argv[1:])
        for startup_only in ((False, True) if not clear else (True,)):
            print("startup and clear" if clear else f"startup only {startup_only}")
            with tempfile.TemporaryDirectory() as tmp, ThreadingHTTPServer(
                    ("127.0.0.1", 0), LifecycleSink) as sink:
                thread = threading.Thread(target=sink.serve_forever, daemon=True)
                thread.start()
                try:
                    probe(Path(tmp), sink, startup_only, clear)
                finally:
                    sink.shutdown()
                    thread.join()
