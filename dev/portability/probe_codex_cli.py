"""Run explicitly with python3 dev/portability/probe_codex_cli.py on Linux.

Checks the real CLI's first request against a loopback-only HTTP sink.
No model response, API key, personal profile or installed plugin is involved.
Only run in a clean development environment without system-managed hooks.
Next: use a scripted local response to capture the PreToolUse event shape.
"""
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
    (home / "ran").touch()
    output = session_output("codex", "SessionStart",
                            home / ".claude/self-improve/settings.md",
                            (home / ".claude/rules/conventions.md").read_text)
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
    (config / "hooks.json").write_text(json.dumps({"hooks": hooks}))
    subprocess.run(["bash", str(HELPER), "note", "conventions", "--session", "sample"],
                   cwd=work, env=env, input=MARKER + "\n", text=True,
                   capture_output=True, check=True, timeout=10)
    settings = home / ".claude/self-improve/settings.md"
    for consent in ("missing", "no", "yes", "no"):
        if consent == "missing":
            settings.unlink(missing_ok=True)
        else:
            settings.write_text(f"deliver_codex: {consent}\n")
        (home / "ran").unlink(missing_ok=True)
        server.results = []
        # Only our fixed command in a fresh home and empty non-project cwd.
        result = subprocess.run(["codex", "exec", "--ephemeral", "--skip-git-repo-check",
                                 "--dangerously-bypass-hook-trust", "--sandbox", "read-only",
                                 "Return the word ready."], env=env, cwd=work,
                                stdin=subprocess.DEVNULL, text=True, capture_output=True, timeout=25)
        expected = (1, 1) if consent == "yes" else (0, 0)
        print(consent, (home / "ran").exists(), server.results)
        if not (home / "ran").exists() or server.results != [expected]:
            print("CLI exit status", result.returncode)
            raise RuntimeError("missing hook or unexpected marker counts")


MARKER = "Fixture charts use violet hexagons."


class Sink(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        if self.path == "/v1/responses":
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            developer = [item for item in body["input"] if item.get("role") == "developer"]
            self.server.results.append((json.dumps(body).count(MARKER),
                                        json.dumps(developer).count(MARKER)))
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
