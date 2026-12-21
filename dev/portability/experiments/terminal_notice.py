"""Interactive offline F42 probe. See terminal_notice.md."""
from http.server import ThreadingHTTPServer
import io
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
import threading
import time

import pexpect

from topic_transport import W, C, PINS, pinned, require, session, frame
from probe_lifecycle import LifecycleSink

WARNING = "conventions loaded 0, skipped 1 (lines 3)."
EMPTY = "No personal lines loaded."
GOOD, BAD = "thrushmark", "heronmark"


def terminal(env, work):
    child = pexpect.spawn("codex", ["--no-daemon", "--no-alt-screen", "--sandbox", "read-only"],
                          env=env, cwd=str(work), dimensions=(40, 150),
                          encoding="utf8", codec_errors="replace")
    stream = io.StringIO()
    child.logfile_read = stream

    def wait(state):
        end = time.monotonic() + 15
        while time.monotonic() < end:
            index = child.expect_exact(["\x1b[6n", f"state={state}:app=codex",
                                        pexpect.TIMEOUT, pexpect.EOF], timeout=1)
            if index == 0:
                child.send("\x1b[1;1R")
            elif index == 1:
                return
            elif index == 3:
                break
        raise RuntimeError("terminal did not reach " + state)

    try:
        wait("idle")
        child.send("\x1b[200~Return the word ready.\x1b[201~")
        time.sleep(.5)
        child.send("\r")
        wait("done")
        child.expect_exact(pexpect.TIMEOUT, timeout=.6)
    finally:
        child.close(force=True)
    # Exclude OSC metadata and CSI sequences from the printed character test.
    text = re.sub(r"\x1b\].*?(?:\x07|\x1b\\)", "", stream.getvalue(), flags=re.S)
    return re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", text)


def trial(home, source, server, case, seen):
    cfg, work, tmp = home / ".codex", home / "empty", home / "tmp"
    hooks = home / "plugin/hooks"
    for directory in (cfg, work, tmp, hooks):
        directory.mkdir(parents=True)
    for name, digest in PINS.items():
        (hooks / name).write_bytes(pinned(source / "hooks" / name, digest))
    env = dict(PATH=os.environ["PATH"], HOME=str(home), USERPROFILE=str(home),
               CODEX_HOME=str(cfg), TMPDIR=str(tmp), NO_PROXY="127.0.0.1",
               GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null",
               TERM="xterm-256color", LANG="C.UTF-8")
    (home / "offline-fixture").touch()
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
[projects.{json.dumps(str(work))}]
trust_level = "trusted"
""")
    cmd = shlex.join([sys.executable, "-B", str(Path(__file__).with_name("topic_transport.py").resolve()),
                      "--hook", "8192"])
    handler = {"type": "command", "command": cmd}
    (cfg / "hooks.json").write_text(json.dumps({"hooks": {"SessionStart": [
        {"matcher": "startup", "hooks": [handler]}]}}))
    info = session(env, work, cmd, "untrusted", inspect_only=True)
    with conf.open("a") as out:
        out.write(f'\n[hooks.state.{json.dumps(info["key"])}]\n')
        out.write(f'trusted_hash = {json.dumps(info["currentHash"])}\n')

    def save(topic, marker, *flags):
        result = subprocess.run(["bash", hooks / "si.sh", "note", topic, "--session", "test", *flags],
                                input=f"Use {marker}.\n", text=True, capture_output=True,
                                check=True, env=env, cwd=work, timeout=10)
        require(result.stdout.startswith("Saved:"), "seed")
        return home / ".claude/rules" / (topic + ".md")

    users = []
    if case != "total":
        users.append([W, save(W, GOOD).read_text().splitlines()[2]])
    note = save(C, BAD, "--found", "inspect demo.md")
    observations = []
    if case == "healthy":
        observations.append([C, note.read_text().splitlines()[2]])
    else:
        note.write_text(note.read_text().rstrip()[:-1] + "\n")
    enabled = case != "disabled"
    (home / "settings.md").write_text("deliver_codex: yes\n" if enabled else "deliver_codex: no\n")
    expected = frame(users, observations) if enabled and users else ""
    notice = {"partial": WARNING, "total": WARNING + " " + EMPTY}.get(case, "")
    wanted = {"systemMessage": notice} if notice else {}
    if expected:
        wanted["hookSpecificOutput"] = {"hookEventName": "SessionStart", "additionalContext": expected}

    def snapshot():
        return {p: p.read_bytes() for p in (home / ".claude").rglob("*") if p.is_file()}

    before = snapshot()
    server.requests, server.reply = [], "Done."
    text = terminal(env, work)
    tid, actual = json.loads((home / "receipt").read_text())
    require(tid and tid not in seen and actual == wanted and before == snapshot(), "wrong receipt or store")
    seen.add(tid)
    primary = 0
    for headers, body in server.requests:
        raw = json.dumps(body)
        dev = json.dumps([m for m in body["input"] if m.get("role") == "developer"])
        main = headers.get("thread-id") == tid
        primary += int(main)
        if main:
            require(headers.get("session-id") == tid, "wrong session")
        for marker in (GOOD, BAD):
            require(raw.count(marker) == dev.count(marker) == int(main and marker in expected),
                    "request marker")
        if expected:
            require(dev.count(json.dumps(expected)[1:-1]) == int(main), "payload")
        require(WARNING not in raw and EMPTY not in raw, "notice in request")
    require(primary == 1 and len(server.requests) > 1, "request coverage")
    require(GOOD not in text and BAD not in text, "note text in terminal")
    matched = notice in text if notice else WARNING not in text and EMPTY not in text
    print(case, "matched", matched, "warnings", text.count(WARNING), "empty", text.count(EMPTY),
          "requests", len(server.requests), flush=True)
    return matched


if __name__ == "__main__":
    source = Path(sys.argv[1]).resolve()
    seen, results = set(), []
    with ThreadingHTTPServer(("127.0.0.1", 0), LifecycleSink) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            for case in ("partial", "total", "healthy", "disabled"):
                with tempfile.TemporaryDirectory() as folder:
                    results.append(trial(Path(folder), source, server, case, seen))
        finally:
            server.shutdown()
    require(all(results), "review terminal visibility")
