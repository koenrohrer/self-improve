"""Run explicitly with python3 dev/portability/probe_codex_cli.py on Linux.

Checks the real CLI's first request against a loopback-only HTTP sink.
No model response, API key, personal profile or installed plugin is involved.
Only run in a clean development environment without system-managed hooks.
Normal unreviewed runs bracket the one-run trust override. No trust is persisted by this script.
"""
import hashlib
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

from test_delivery import session_output, HELPER


def hook():
    home = Path.home()
    if not (home / "offline-fixture").is_file() or home / ".codex" != Path(os.environ["CODEX_HOME"]):
        raise RuntimeError("disposable profile required")
    event = json.load(sys.stdin)
    if event["hook_event_name"] != "SessionStart" or not event["session_id"]:
        raise ValueError("unexpected event")
    # Record success only after the loader returns, including on a missing note.
    def read_fixture():
        try:
            return (home / ".claude/rules/violetchartfixture.md").read_text()
        except FileNotFoundError:
            return ""

    output = session_output("codex", "SessionStart",
                            home / ".claude/self-improve/settings.md",
                            read_fixture)
    (home / "ran").write_text(hashlib.sha256(event["session_id"].encode()).hexdigest())
    print(json.dumps(output))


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
    print(version)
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
    command = shlex.join([sys.executable, str(Path(__file__).resolve()), "--hook"])
    hooks = {"SessionStart": [{"hooks": [{"type": "command", "command": command}]}]}
    # First establish what the CLI sends with no hooks or note store.
    server.results = []
    common = ["codex", "exec", "--ephemeral", "--skip-git-repo-check", "--sandbox", "read-only"]
    def request(extra):
        return subprocess.run(common + extra + ["Return the word ready."], env=env, cwd=work,
                              stdin=subprocess.DEVNULL, text=True, capture_output=True, timeout=25)

    server.markers = (MARKER, CORRECTED)
    request([])
    print("baseline", server.results)
    if server.results != [((0, 0), (0, 0), ())]:
        raise RuntimeError("unexpected baseline or missing request")
    (config / "hooks.json").write_text(json.dumps({"hooks": hooks}))
    subprocess.run(["bash", str(HELPER), "note", "violetchartfixture", "--session", "sample"],
                   cwd=work, env=env, input=MARKER + "\n", text=True,
                   capture_output=True, check=True, timeout=10)
    settings = home / ".claude/self-improve/settings.md"
    for override, consent in ((False, "yes"), (True, "missing"), (True, "no"),
                              (True, "yes"), (True, "no"), (False, "yes")):
        if consent == "missing":
            settings.unlink(missing_ok=True)
        else:
            settings.write_text(f"deliver_codex: {consent}\n")
        (home / "ran").unlink(missing_ok=True)
        server.results = []
        # Only our fixed command in a fresh home and empty non-project cwd.
        trust = ["--dangerously-bypass-hook-trust"] if override else []
        result = request(trust)
        count = int(override and consent == "yes")
        ran = (home / "ran").exists()
        print("override" if override else "unreviewed", consent, ran, server.results)
        if ran != override or server.results != [((count, count), (0, 0), ())]:
            print("CLI exit status", result.returncode)
            raise RuntimeError("missing hook or unexpected marker counts")

    # The disposable harness alone edits the store. No CLI tool gets write access.
    note = home / ".claude/rules/violetchartfixture.md"
    log = home / ".claude/self-improve/log.md"
    sessions = set()

    def fresh(stage, expected):
        marker = home / "ran"
        marker.unlink(missing_ok=True)
        server.results = []
        snapshot = (note.read_bytes() if note.exists() else None, log.read_bytes())
        request(["--dangerously-bypass-hook-trust"])
        fingerprint = marker.read_text()
        if not fingerprint or fingerprint in sessions:
            raise RuntimeError("session identity reused")
        sessions.add(fingerprint)
        counts = tuple((int(item == expected),) * 2 for item in server.markers)
        if server.results != [(*counts, ())]:
            raise RuntimeError("stale or missing context at " + stage)
        if snapshot != (note.read_bytes() if note.exists() else None, log.read_bytes()):
            raise RuntimeError("CLI modified the fixture store")
        print(stage, server.results)

    def change(*flags, line=""):
        subprocess.run(["bash", str(HELPER), "note", "violetchartfixture", "--session",
                        "sample", *flags], cwd=work, env=env, input=line + "\n",
                       text=True, capture_output=True, check=True, timeout=10)

    settings.write_text("deliver_codex: yes\n")
    original = note.read_bytes()
    fresh("original", MARKER)
    change("--replace", MARKER, line=CORRECTED)
    if MARKER in note.read_text() or CORRECTED not in note.read_text():
        raise RuntimeError("correction failed")
    if not all(item in log.read_text() for item in server.markers):
        raise RuntimeError("missing history control")
    fresh("corrected", CORRECTED)
    settings.write_text("deliver_codex: no\n")
    fresh("revoked after correction", None)
    settings.write_text("deliver_codex: yes\n")
    fresh("re-enabled", CORRECTED)
    # A scripted inverse replacement, not a natural-language undo test.
    change("--replace", CORRECTED, line=MARKER)
    if note.read_bytes() != original:
        raise RuntimeError("inverse replacement did not restore the original")
    fresh("restored", MARKER)
    change("--remove", MARKER, "--ok")
    if note.exists() or not all(item in log.read_text() for item in server.markers):
        raise RuntimeError("expected only the history to retain the fixture")
    fresh("removed", None)


CORRECTED = "Fixture charts use amber circles."
MARKER = "Fixture charts use violet hexagons."


class Sink(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        if self.path == "/v1/responses":
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            developer = [item for item in body["input"] if item.get("role") == "developer"]
            raw = json.dumps(body)
            # "conventions" already occurs in the CLI developer instructions.
            traces = tuple(key for key in ("violetchartfixture", ".claude/rules", "deliver_codex")
                           if key in raw)
            context = json.dumps(developer)
            counts = [(raw.count(item), context.count(item)) for item in self.server.markers]
            self.server.results.append((*counts, traces))
        self.send_error(400, "End of offline probe")


if __name__ == "__main__":
    if sys.argv[1:] == ["--hook"]:
        hook()
    elif not sys.argv[1:]:
        with tempfile.TemporaryDirectory() as tmp, HTTPServer(("127.0.0.1", 0), Sink) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                probe(Path(tmp), server)
            finally:
                server.shutdown()
                thread.join()
