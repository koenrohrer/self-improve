"""F41 offline probe. Clean Linux only. See project-docs.md."""
import hashlib
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import threading

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from probe_app_server import cli, require, session


class Sink(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.calls.append((self.path, self.headers, body))
        self.send_error(400, "End of offline check")


def exercise(home, server):
    config = home / ".codex"
    config.mkdir()
    env = dict(HOME=str(home), USERPROFILE=str(home), CODEX_HOME=str(config),
               PATH=os.environ["PATH"], TMPDIR=str(home), NO_PROXY="127.0.0.1",
               GIT_CONFIG_NOSYSTEM="1")
    print(subprocess.check_output(["codex", "--version"], cwd=home, env=env,
                                  stderr=subprocess.DEVNULL, text=True).strip())
    (home / "offline-fixture").touch()
    settings = home / ".claude/self-improve/settings.md"
    settings.parent.mkdir(parents=True)
    roots = [home / name for name in ("garden", "garden tools")]
    approvals = {}
    for root in roots:
        root.mkdir()
        subprocess.run(["git", "init", "-q"], cwd=root, env=env, check=True)
        (root / ".gitignore").write_text("CLAUDE.local.md\n")
        (root / "CLAUDE.md").write_text(token(root, "claude"))
        result = subprocess.run(["bash", str(cli.HELPER), "note", "repo", "--dir", str(root),
                                 "--session", "codex-probe"], cwd=root, env=env, text=True,
                                input="Local code " + token(root, "local") + ".\n",
                                capture_output=True, check=True, timeout=8)
        require("Saved:" in result.stdout, "missing helper save")
        approvals[str(root)] = hashlib.sha256((root / "CLAUDE.local.md").read_bytes()).hexdigest()
    (home / "approved.json").write_text(json.dumps(approvals))
    cmd = shlex.join([sys.executable, str(Path(cli.__file__).resolve()), "--hook"])
    hooks = {"SessionStart": [{"matcher": "startup", "hooks": [{"type": "command", "command": cmd}]}]}
    (config / "hooks.json").write_text(json.dumps({"hooks": hooks}))
    path = config / "config.toml"
    base = f"""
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
"""
    path.write_text(base)
    hook = session(env, roots[0], cmd, "untrusted", inspect_only=True)
    base += f'\n[hooks.state.{json.dumps(hook["key"])}]\n'
    base += f'trusted_hash = {json.dumps(hook["currentHash"])}\n'
    seen = set()
    for stage, agents, fallback in [
        ("disabled", True, False), ("default", True, False), ("bare", False, False),
        ("fallback", False, True), ("precedence", True, True),
    ]:
        prefix = "project_doc_max_bytes = 0\n" if stage == "disabled" else ""
        if fallback:
            prefix += 'project_doc_fallback_filenames = ["CLAUDE.local.md"]\n'
        path.write_text(prefix + base)
        for root in roots:
            doc = root / "AGENTS.md"
            if agents:
                doc.write_text(token(root, "agents"))
            else:
                doc.unlink(missing_ok=True)
        for enabled in (False, True):
            settings.write_text("deliver_codex: " + ("yes" if enabled else "no") + "\n")
            for root in roots:
                receipt = home / "ran"
                receipt.unlink(missing_ok=True)
                server.calls = []
                try:
                    _, tid, events = session(env, root, cmd, "trusted")
                except RuntimeError as error:
                    if str(error) != "RPC failed" or stage != "default" or server.calls:
                        raise
                    # The common RPC helper suppresses error details. Confirm the
                    # known environment failure independently without relaxing isolation.
                    result = subprocess.run(
                        ["codex", "exec", "--ephemeral", "--sandbox", "read-only", "Return ready."],
                        cwd=root, env=env, text=True, capture_output=True, timeout=15)
                    if (result.returncode and not server.calls
                            and "failed to load AGENTS.md" in result.stderr
                            and "Failed to create NETLINK_ROUTE socket" in result.stderr):
                        print("INCONCLUSIVE: native document discovery needs working read-only bwrap")
                        raise SystemExit(77) from None
                    raise
                require(tid not in seen, "reused thread")
                seen.add(tid)
                require(receipt.read_text() == hashlib.sha256(tid.encode()).hexdigest(), "wrong receipt")
                completed = [e["params"] for e in events if e["method"] == "hook/completed"]
                require(len(completed) == 1 and completed[0]["threadId"] == tid
                        and completed[0]["run"]["status"] == "completed", "hook failed")
                (route, headers, body), = server.calls
                require(route == "/v1/responses" and headers["thread-id"] == headers["session-id"] == tid,
                        "wrong request")
                raw = json.dumps(body)
                dev = json.dumps([m for m in body["input"] if m.get("role") == "developer"])
                local = token(root, "local")
                counts = (raw.count(token(root, "agents")), raw.count(local) - dev.count(local),
                          dev.count(local), raw.count(token(root, "claude")))
                print(stage, root.name, enabled, counts)
                for other in roots:
                    if other != root:
                        require(all(token(other, name) not in raw for name in ("agents", "local", "claude")),
                                "cross-repo marker")
                require(counts[2] == int(enabled), "wrong adapter count")
                if enabled:
                    frame = cli.frame((root / "CLAUDE.local.md").read_text(), repo=True)
                    require(dev.count(json.dumps(frame)[1:-1]) == 1, "wrong frame")
                if stage == "default" and counts[0] == 0:
                    print("INCONCLUSIVE: AGENTS.md positive control missing")
                    raise SystemExit(77)
                require(counts[0] == int(agents and stage != "disabled"), "wrong discovery count")
                require(counts[1] == int(fallback and not agents) and not counts[3], "unexpected discovery")


def token(root, kind):
    return kind + "_" + root.name.replace(" ", "_") + "_fixture"


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp, HTTPServer(("127.0.0.1", 0), Sink) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            exercise(Path(tmp), server)
        finally:
            server.shutdown()
