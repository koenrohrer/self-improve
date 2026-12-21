"""Pinned Codex builds. See shared_history.md."""
from http.server import ThreadingHTTPServer
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import threading

from active_topics import CONTRACT
from P2b_registration import payload
from P2b_transport import require, session
from probe_lifecycle import LifecycleSink
from shared_start import route, unique_fields
from test_shared_start import ON, PINS, pinned

OLD, NEW, PRIVATE = "bluejayfixture", "goldwrenfixture", "rubyowlfixture"


def hook():
    profile = Path.home()
    lab = profile.parent
    require((lab / "offline-fixture").is_file() and profile == lab / "codex"
            and Path(os.environ["CODEX_HOME"]) == lab / ".codex", "wrong profile")
    event = json.load(sys.stdin, object_pairs_hook=unique_fields)
    require(isinstance(event.pop("transcript_path"), str) and isinstance(event.pop("model"), str)
            and isinstance(event.pop("permission_mode"), str), "metadata changed")
    out = route(["codex", "SessionStart"], profile, Path.cwd(), event)
    frame = out.get("hookSpecificOutput", {}).get("additionalContext", "")
    with (lab / "receipts").open("a") as log:
        print(json.dumps([event["session_id"], event["source"], len(frame.encode())]), file=log)
    print(json.dumps(out))


def install_codex(lab, work, server, command, versions):
    cfg = lab / ".codex"
    env = dict(PATH=os.environ["PATH"], HOME=str(lab / "codex"), USERPROFILE=str(lab / "codex"),
               CODEX_HOME=str(cfg), TMPDIR=str(lab), NO_PROXY="127.0.0.1",
               GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null")
    version = subprocess.check_output(["codex", "--version"], env=env, cwd=work,
                                      text=True, stderr=subprocess.DEVNULL).strip()
    require(version in versions, "unverified build")
    conf = cfg / "config.toml"
    conf.write_text(f"""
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
    group = dict(matcher="^startup$", hooks=[dict(type="command", command=command)])
    (cfg / "hooks.json").write_text(json.dumps({"hooks": {"SessionStart": [group]}}))
    info = session(env, work, command, "untrusted", inspect_only=True)
    with conf.open("a") as out:
        out.write(f'\n[hooks.state.{json.dumps(info["key"])}]\n')
        out.write(f'trusted_hash = {json.dumps(info["currentHash"])}\n')
    return env


def trial(lab, server, source):
    work, cfg, home = lab / "a", lab / ".codex", lab / "shared"
    hooks = home / "plugin/hooks"
    for folder in (work, cfg, hooks, lab / "codex/seen", lab / "copilot/seen"):
        folder.mkdir(parents=True)
    for name, digest in PINS.items():
        (hooks / name).write_bytes(pinned(source / "hooks" / name, digest))
    (lab / "offline-fixture").touch()
    command = shlex.join([sys.executable, "-B", str(Path(__file__).resolve()), "--hook"])
    env = install_codex(lab, work, server, command, ("codex-cli 0.172.0-alpha.2", "codex-cli 0.179.0"))

    def edit(marker, *flags, topic="ledger"):
        child = dict(PATH="/usr/bin:/bin", HOME=str(home), USERPROFILE=str(home),
                     TMPDIR=str(lab), GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null",
                     SELF_IMPROVE_TODAY="2026-12-21")
        result = subprocess.run(["bash", hooks / "si.sh", "note", topic, "--session", "seed", *flags],
                                input=f"Use {marker}.\n" if marker else "", env=child, cwd=work,
                                check=True, text=True, capture_output=True, timeout=10)
        require(result.stdout.startswith("Saved:" if marker else "Removed:"), "helper")
        note = home / ".claude/rules" / (topic + ".md")
        if not marker:
            require(not note.exists(), "still present")
            return ""
        row, = note.read_text().splitlines()[2:]
        require(marker in row, "wrong value")
        fields = dict(user=[["ledger.md", row]], observations=[], checkout=[], repository="")
        return CONTRACT + json.dumps(fields, separators=(",", ":"))

    def snapshot():
        return {p: p.read_bytes() for p in home.rglob("*") if p.is_file()}

    receipts = lab / "receipts"
    seen = set()

    def check(label, expected, method="start", parent=None, turns=1, copilot=None):
        before = snapshot()
        receipts.write_text("")
        offset = len(server.requests)

        def lifecycle(send, until, events):
            params = dict(cwd=str(work), sandbox="read-only", approvalPolicy="never")
            if parent:
                params["threadId"] = parent
            send("thread/" + method, params, 3)
            tid = until("id", 3)["result"]["thread"]["id"]
            for n in range(turns):
                send("turn/start", dict(threadId=tid, input=[dict(type="text", text=f"Fixture {n}.")]), n + 4)
                done = until("method", "turn/completed")["params"]
                require(done["threadId"] == tid and done["turn"]["status"] == "completed", "turn")
            return tid

        tid = session(env, work, command, "trusted", lifecycle=lifecycle)
        require(tid and (tid == parent if method == "resume" else tid not in seen), "identity")
        seen.add(tid)
        calls = server.requests[offset:]
        size = len(expected.encode())
        lines = [json.loads(line) for line in receipts.read_text().splitlines()]
        require(lines == ([] if parent else [[tid, "startup", size]]), label + " hook")
        require(len(calls) == turns, label + " requests")
        for headers, body in calls:
            require(headers["thread-id"] == headers["session-id"] == tid, "request identity")
            raw = json.dumps(body)
            dev = json.dumps([m for m in body["input"] if m.get("role") == "developer"])
            if expected:
                exact = json.dumps(expected)[1:-1]
                require(raw.count(exact) == dev.count(exact) == 1, label + " frame")
            else:
                require(json.dumps(CONTRACT)[1:-1] not in raw, "unexpected frame")
            for word in (OLD, NEW, PRIVATE):
                require(raw.count(word) == dev.count(word) == expected.count(word), label + " marker")
        if not parent:
            data = payload("sessionStart", work, "startup", tid)
            data["sessionId"] = tid
            peer = route(["copilot", "sessionStart"], lab / "copilot", work, data)
            require(peer == ({"additionalContext": copilot or expected} if copilot or expected else {}),
                    "synthetic peer")
        require(snapshot() == before, "reader modified store")
        print(label, "hook bytes", sum(row[2] for row in lines), "request frame bytes", size * turns)
        return tid

    policy = home / "editor-settings"
    policy.write_text(ON)
    edit(PRIVATE, topic="about-me")
    original = edit(OLD)
    first = check("ten turns", original, turns=10)
    changed = edit(NEW, "--replace", OLD)
    check("fork", original, "fork", first)
    check("resume", original, "resume", first)
    check("corrected", changed)
    policy.write_text(ON.replace("vscode_codex: yes", "vscode_codex: no"))
    check("revoked", "", copilot=changed)
    policy.write_text(ON)
    require(edit(OLD, "--replace", NEW) == original, "reverse edit")
    check("restored", original)
    check("removed", edit("", "--remove", OLD))


if __name__ == "__main__":
    if sys.argv[1:] == ["--hook"]:
        hook()
    else:
        with tempfile.TemporaryDirectory() as folder, ThreadingHTTPServer(
                ("127.0.0.1", 0), LifecycleSink) as server:
            server.requests = []
            server.reply = "Done."
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                trial(Path(folder).resolve(), server, Path(sys.argv[1]).resolve())
            finally:
                server.shutdown()
                thread.join()
