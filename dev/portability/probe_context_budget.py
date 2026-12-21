"""Linux, synthetic Codex exec transport only. No inference or plugin install.
Use a clean environment without managed hooks. The one-run trust override
covers only this file's fixed command in the disposable profile.
https://developers.openai.com/codex/hooks/#large-hook-output
"""
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import threading

import probe_codex_cli as cli


FULL = (cli.HELPER.parents[1] / "context/standing-rules-full.md").read_text(encoding="utf-8")
HEAD, MID, TAIL = "fixture-head-419", "fixture-middle-582", "fixture-tail-731"


def payload(size, unit, escape=False):
    def render(text):
        return FULL + cli.LABEL + json.dumps(text, ensure_ascii=escape)

    empty = render(HEAD + MID + TAIL)
    count, extra = divmod(size - len(empty.encode()), len(unit.encode()))
    if count < 0:
        raise ValueError("target smaller than rules")
    return render(HEAD + unit * (count // 2) + MID + unit * (count - count // 2) + "x" * extra + TAIL)


def hook():
    home = Path.home()
    if not (home / "offline-fixture").is_file() or home / ".codex" != Path(os.environ["CODEX_HOME"]):
        raise RuntimeError("disposable profile required")
    event = json.load(sys.stdin)
    if event["hook_event_name"] != "SessionStart" or not event["session_id"]:
        raise ValueError("unexpected event")
    args = json.loads((home / "case.json").read_text())
    output = cli.session_output("codex", "SessionStart", home / "settings.md", lambda: payload(*args))
    print(json.dumps(output))


class Sink(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        developer = json.dumps([m for m in body["input"] if m.get("role") == "developer"])
        block = json.dumps(self.server.expected)[1:-1]
        self.server.results.append((developer.count(block), "hook_outputs/" in developer,
                                    tuple(developer.count(k) for k in (HEAD, MID, TAIL))))
        self.send_error(400, "End of transport probe")


def probe(home, server):
    config, work, tmp = home / ".codex", home / "empty", home / "tmp"
    for path in (config, work, tmp):
        path.mkdir()
    env = dict(PATH=os.environ["PATH"], HOME=str(home), USERPROFILE=str(home),
               TMPDIR=str(tmp), CODEX_HOME=str(config), NO_PROXY="127.0.0.1")
    (home / "offline-fixture").touch()
    (home / "settings.md").write_text("deliver_codex: yes\n")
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
    command = shlex.join([sys.executable, str(Path(__file__).resolve()), "--hook"])
    print(subprocess.check_output(["codex", "--version"], cwd=work, env=env,
                                  stderr=subprocess.DEVNULL, text=True).strip())

    def check(size, unit="x", escape=False, limit=None):
        handler = {"type": "command", "command": command}
        if limit is not None:
            handler["additionalContextLimit"] = limit
        (config / "hooks.json").write_text(json.dumps({"hooks": {
            "SessionStart": [{"hooks": [handler]}]}}))
        args = [size, unit, escape]
        (home / "case.json").write_text(json.dumps(args))
        server.results = []
        server.expected = payload(*args)
        before = set(tmp.rglob("*.txt"))
        subprocess.run(["codex", "exec", "--ephemeral", "--skip-git-repo-check", "--sandbox",
                        "read-only", "--dangerously-bypass-hook-trust", "Return the word ready."],
                       env=env, cwd=work, stdin=subprocess.DEVNULL, capture_output=True, timeout=25)
        files = [p for p in set(tmp.rglob("*.txt")) - before if "hook_outputs" in p.parts]
        length = len(server.expected.encode())
        if not escape and length != size:
            raise RuntimeError("incorrect fixture size")
        # Observed boundary on the pinned build, not a general tokenizer.
        spill = length > 4 * (limit or 2500)
        if len(server.results) != 1:
            raise RuntimeError("missing or duplicate loopback request")
        complete, reference, counts = server.results[0]
        if (complete != int(not spill) or reference != spill or len(files) != int(spill)
                or any(p.read_bytes() != server.expected.encode() for p in files)):
            raise RuntimeError(f"review hook output behavior at {length} bytes")
        if not spill and counts != (1, 1, 1):
            raise RuntimeError("incomplete marker coverage")
        if length == 24000 and counts != (1, 0, 1):
            raise RuntimeError("review preview shape")
        print(length, unit, "escaped" if escape else "utf8", limit or "default",
              "preview and file" if spill else "intact", counts)

    for size in (5000, 8192, 9999, 10000, 10001, 12000, 24000):
        check(size)
    check(10000, "茶")
    check(10001, "茶")
    check(8192, "茶")
    check(8192, "茶", True)
    check(8192, "🌱")
    check(8192, "🌱", True)
    check(8192, limit=1500)
    check(12000, limit=4000)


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
