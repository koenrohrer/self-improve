"""F58 offline transport only. See peer_delivery.md."""
import argparse
from http.server import HTTPServer
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import threading

import P2b_transport as fixture
from copilot_release import stage
from probe_app_server import HistorySink, require, session

OLD, NEW, EXTRA = fixture.OLD, fixture.NEW, fixture.EXTRA
sentence = fixture.sentence


def trial(source, home, server, extend):
    plugin = home / "plugin"
    stage(source, plugin)
    work, config = home / "empty", home / ".codex"
    work.mkdir()
    config.mkdir()
    (home / "offline-fixture").touch()
    (home / "settings.md").write_text("deliver_codex: yes\n")
    env = dict(PATH=os.environ["PATH"], HOME=str(home), USERPROFILE=str(home),
               CODEX_HOME=str(config), TMPDIR=str(home), NO_PROXY="127.0.0.1",
               GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null")
    print(subprocess.check_output(["codex", "--version"], cwd=work, env=env,
                                  text=True, stderr=subprocess.DEVNULL).strip())
    cfg = config / "config.toml"
    cfg.write_text(f"""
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
    command = shlex.join([sys.executable, fixture.__file__, "--startup"])
    hooks = {"SessionStart": [{"matcher": "startup", "hooks": [{"type": "command", "command": command}]}]}
    (config / "hooks.json").write_text(json.dumps({"hooks": hooks}))
    hook = session(env, work, command, "untrusted", inspect_only=True)
    with cfg.open("a") as out:
        out.write(f'\n[hooks.state.{json.dumps(hook["key"])}]\n')
        out.write(f'trusted_hash = {json.dumps(hook["currentHash"])}\n')

    def helper(*args, line=""):
        return subprocess.run(["bash", plugin / "hooks/si.sh", *args], input=line + "\n",
                              env=env, cwd=work, text=True, check=True,
                              capture_output=True, timeout=10).stdout

    def save(sid, line, *flags):
        reply = helper("note", "conventions", "--session", sid, *flags, line=line)
        require(reply.startswith("Saved:"), "unexpected helper reply")
        return reply

    note, repo, log = fixture.paths(home)
    save("seed", sentence(OLD))
    save("seed", sentence(fixture.FOUND), "--found", "inspect fixture.md")
    repo.write_text(fixture.FORGED)
    receipt = home / "receipt"
    server.requests = []
    seen = set()
    peer = sentence(OLD) + " Except for " + EXTRA + "." if extend else sentence(NEW)

    def sequence(tid, hook, events):
        fresh = bool(seen)
        require(tid and tid not in seen, "thread reused")
        seen.add(tid)
        for turn in range(1 if fresh else 2):
            if turn:
                save("peer", peer, "--replace", sentence(OLD))
                require(peer in note.read_text(), "peer change missing")
            receipt.unlink(missing_ok=True)
            before = [p.read_bytes() for p in (note, repo, log)]
            count = len(server.requests)
            yield "Return the word ready."
            require(len(server.requests) == count + 1, "unexpected request count")
            headers, body = server.requests[-1]
            require(headers["thread-id"] == headers["session-id"] == tid, "wrong thread")
            require(before == [p.read_bytes() for p in (note, repo, log)], "store mutated")
            done, = [e["params"] for e in events if e["method"] == "turn/completed"]
            require(done["threadId"] == tid and done["turn"]["status"] == "completed", "turn failed")
            runs = [e["params"] for e in events if e["method"] == "hook/completed"]
            expected = (None if extend else NEW) if fresh else OLD
            if turn:
                require(not runs and not receipt.exists(), "startup repeated")
            else:
                run, = runs
                require(run["threadId"] == tid and run["run"]["status"] == "completed"
                        and run["run"]["eventName"] == "sessionStart"
                        and json.loads(receipt.read_text()) == [tid, bool(expected)], "wrong hook")
            raw = json.dumps(body)
            dev = json.dumps([m for m in body["input"] if m.get("role") == "developer"])
            for token in (OLD, NEW, EXTRA, fixture.FOUND, fixture.FORGED, fixture.LABEL[:30]):
                wanted = int(bool(expected) and token in
                             (expected, fixture.FOUND, fixture.FORGED, fixture.LABEL[:30]))
                require(raw.count(token) == dev.count(token) == wanted, "unexpected transport")
            print("fresh" if fresh else "continuing" if turn else "initial",
                  "old" if expected == OLD else "new" if expected else "withheld")

    for _ in range(2):
        session(env, work, command, "trusted", sequence=sequence)
    require(len(seen) == 2 and len(server.requests) == 3, "incomplete trial")
    if extend:
        require(peer in helper("told", str(work)), "told missing exception")
        reply = save("stale", sentence(NEW), "--replace", sentence(OLD))
        require(peer in reply and EXTRA not in note.read_text() and sentence(NEW) in note.read_text()
                and peer in log.read_text(), "unexpected correction evidence")
        print("exception in told, replacement reply and log, absent from corrected note")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plugin", type=Path)
    source = parser.parse_args().plugin
    with HTTPServer(("127.0.0.1", 0), HistorySink) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            for extend in (False, True):
                with tempfile.TemporaryDirectory() as folder:
                    trial(source, Path(folder), server, extend)
        finally:
            server.shutdown()
