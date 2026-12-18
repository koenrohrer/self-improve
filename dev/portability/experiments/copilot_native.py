"""Offline only. Pass the absolute path to a disposable Copilot CLI 1.0.129."""
from http.server import HTTPServer
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import threading

from P2b_copilot import event_status
from P2b_transport import Sink, require

MARKERS = {"sessionStart": "si-start-azurelark", "userPromptSubmitted": "si-prompt-goldwren"}
PROMPT = "Report fixture amberjay."


def hook(name):
    home = Path.home()
    require(Path.cwd() == home / "repo" and (home / "offline-fixture").exists(), "fixture")
    event = json.load(sys.stdin)
    record = dict(name=name, sid=event.get("sessionId"), cwd=event.get("cwd") == str(Path.cwd()),
                  project=os.getenv("COPILOT_PROJECT_DIR") == str(Path.cwd()),
                  fields={key: type(value).__name__ for key, value in event.items()})
    if name == "sessionStart":
        record["source"] = event.get("source")
        record["gate"] = event_status(name, event, str(Path.cwd()))
    with (home / "receipts").open("a") as log:
        print(json.dumps(record), file=log)
    print(json.dumps({"additionalContext": MARKERS[name]}))


def trial(home, server, binary):
    repo = home / "repo"
    repo.mkdir()
    (home / "offline-fixture").touch()
    env = dict(PATH=os.environ["PATH"], HOME=str(home), TMPDIR=str(home),
               GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1",
               COPILOT_HOME=str(home / ".copilot"), COPILOT_CACHE_HOME=str(home / "cache"),
               COPILOT_OFFLINE="true", COPILOT_AUTO_UPDATE="false", COPILOT_MODEL="fixture",
               COPILOT_PROVIDER_TYPE="openai", COPILOT_PROVIDER_WIRE_API="completions",
               COPILOT_PROVIDER_BASE_URL=f"http://127.0.0.1:{server.server_port}/v1")
    subprocess.run(["git", "init", "-q"], cwd=repo, env=env, check=True)
    version = subprocess.check_output([binary, "--version"], cwd=repo, env=env, text=True, timeout=10)
    require("GitHub Copilot CLI 1.0.129." in version and "Offline mode is enabled" in version,
            "need offline CLI 1.0.129")
    path = repo / ".github/hooks/test.json"
    path.parent.mkdir(parents=True)
    receipts = home / "receipts"
    for stage in ("absent", "installed", "removed"):
        if stage == "installed":
            hooks = {name: [dict(type="command", bash=shlex.join(
                [sys.executable, "-B", str(Path(__file__).resolve()), "--hook", name]))]
                for name in MARKERS}
            path.write_text(json.dumps(dict(version=1, hooks=hooks)))
        elif stage == "removed":
            path.unlink()
        server.calls = []
        receipts.write_text("")
        result = subprocess.run([binary, "--trust-folder", "--no-auto-update", "-p", PROMPT],
                                env=env, cwd=repo, capture_output=True, timeout=25)
        rows = [json.loads(line) for line in receipts.read_text().splitlines()]
        ids = [row.pop("sid") for row in rows]
        primary = [json.dumps(body["messages"]) for _, _, body in server.calls
                   if PROMPT in json.dumps(body.get("messages", []))]
        counts = [[body.count(m) for m in MARKERS.values()] for body in primary]
        print(stage, "exit", result.returncode, "POSTs", len(server.calls), "primary", counts, rows)
        require(len(primary) == 1 and result.returncode != 0, "missing or repeated primary")
        if stage == "installed":
            require(sorted(row["name"] for row in rows) == sorted(MARKERS)
                    and all(row["cwd"] for row in rows) and all(ids) and len(set(ids)) == 1,
                    "receipt mismatch")
        else:
            require(not rows and not any(m in json.dumps(b) for _, _, b in server.calls
                                         for m in MARKERS.values()), "control leaked")


if __name__ == "__main__":
    if sys.argv[1] == "--hook":
        hook(sys.argv[2])
    else:
        with tempfile.TemporaryDirectory() as tmp, HTTPServer(("127.0.0.1", 0), Sink) as sink:
            threading.Thread(target=sink.serve_forever, daemon=True).start()
            try:
                trial(Path(tmp).resolve(), sink, sys.argv[1])
            finally:
                sink.shutdown()
