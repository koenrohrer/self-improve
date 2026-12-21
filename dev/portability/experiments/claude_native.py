"""Claude Code user rules in the paired Mac fixture. Separate plugin control, no tools or inference."""
from http.server import BaseHTTPRequestHandler
import json
from pathlib import Path
import subprocess

from shared_history import CONTRACT, NEW, OLD, PRIVATE, require

PROMPT, ANSWER = "FixtureMaple00.", "SyntheticReplyBirch"

# Only the disposable home is writable. No Keychain services or external network.
SANDBOX = """
(version 1)
(deny default)
(allow process-exec process-fork sysctl-read)
(allow process-info* signal (target same-sandbox))
(allow file-read-metadata (vnode-type DIRECTORY))
(allow file-read* file-map-executable
    (literal "/") (subpath "/System") (subpath "/usr") (subpath "/bin")
    (subpath "/private/etc") (subpath "/dev") (subpath "/private/var/db/timezone")
    (literal (param "CLI")) (subpath (param "RULES")) (subpath (param "REPO")))
(allow file-read* file-write* (subpath (param "HOME")) (literal "/dev/null"))
(allow network-outbound (remote tcp "localhost:{port}"))
"""


class Messages(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        self.server.paths.append(self.path.split("?")[0])
        if self.server.paths != ["/v1/messages"] or self.headers.get("x-api-key") != "synthetic-only":
            self.send_error(403)
            return
        req = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.requests.append(req)
        if req.get("stream") is not True or req.get("tools") != []:
            self.send_error(400)
            return
        msg = dict(id="msg_local", type="message", role="assistant", model=req["model"], content=[],
                   stop_reason=None, stop_sequence=None, usage=dict(input_tokens=1, output_tokens=1))
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()

        def event(name, **values):
            data = json.dumps(dict(type=name, **values))
            self.wfile.write(f"event: {name}\ndata: {data}\n\n".encode())

        event("message_start", message=msg)
        event("content_block_start", index=0, content_block=dict(type="text", text=""))
        event("content_block_delta", index=0, delta=dict(type="text_delta", text=ANSWER))
        event("content_block_stop", index=0)
        event("message_delta", delta=dict(stop_reason="end_turn", stop_sequence=None), usage=dict(output_tokens=2))
        event("message_stop")


def native(lab, cli, server, *, standalone=False):
    home = lab / "claude"
    config = home / ".claude"
    config.mkdir(parents=True)
    rules = config / "rules" if standalone else lab / "shared/.claude/rules"
    if not standalone:
        (config / "rules").symlink_to(rules)
    env = dict(PATH="/usr/bin:/bin", HOME=str(home), USERPROFILE=str(home), TMPDIR=str(home),
               CLAUDE_CODE_TMPDIR=str(home), CLAUDE_CONFIG_DIR=str(config), CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1",
               ANTHROPIC_API_KEY="synthetic-only", ANTHROPIC_BASE_URL=f"http://127.0.0.1:{server.server_port}",
               GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1")
    seen = set()

    def check(root, current, *, plugin=False):
        cmd = ["/usr/bin/sandbox-exec", "-D", f"CLI={cli}", "-D", f"HOME={home}", "-D", f"RULES={rules}",
               "-D", f"REPO={root}", "-p", SANDBOX.format(port=server.server_port), cli]
        if not seen:
            version = subprocess.check_output(cmd + ["--version"], cwd=root, env=env, text=True, timeout=10)
            require(version.strip() == "2.1.354 (Claude Code)", "Claude build")
        server.requests.clear()
        server.paths.clear()
        if plugin:
            cmd += ["--plugin-dir", home / "plugin"]
        args = ["-p", "--model", "sonnet", "--no-session-persistence",
                "--strict-mcp-config", "--setting-sources", "user", "--tools", "", "--output-format", "json", PROMPT]
        result = subprocess.run(cmd + args, cwd=root, env=env, capture_output=True, timeout=25, check=True)
        reply = json.loads(result.stdout)
        sid = reply["session_id"]
        require(sid and sid not in seen and reply["result"] == ANSWER and reply["is_error"] is False
                and server.paths == ["/v1/messages"], "Claude turn")
        seen.add(sid)
        body, = server.requests
        title = "# Self-improvement rules (from the self-improve plugin)"
        require(json.dumps(body).count(title) == int(plugin), "Claude plugin startup")
        for data in (body, body["messages"]):
            raw = json.dumps(data)
            for marker in (PROMPT, PRIVATE, NEW, OLD, CONTRACT):
                count = int(marker in (current, PRIVATE, PROMPT))
                require(raw.count(json.dumps(marker)[1:-1]) == count, "Claude native rule mismatch")
        print("Claude global user rules", root.name, "preference", int(bool(current)), "about-me 1", "plugin", int(plugin))

    return check


def release_control(lab, cli, server):
    # Bookkeeping needs a writable rules directory independent of the paired reader test.
    check = native(lab, cli, server, standalone=True)
    home = lab / "claude"
    root = lab / "repo"
    root.mkdir()
    env = dict(PATH="/usr/bin:/bin", HOME=str(home), USERPROFILE=str(home), TMPDIR=str(home),
               GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1", SELF_IMPROVE_TODAY="2026-12-21")
    archive = subprocess.check_output(["git", "archive", "7d32003579296c843424584d838ea3dd1450233a", "plugin"],
                                      cwd=Path(__file__).resolve().parents[3], env=env)
    subprocess.run(["tar", "-xf", "-"], cwd=home, env=env, input=archive, check=True)
    rules = home / ".claude/rules"
    notes = {}
    for topic, marker in (("ledger", OLD), ("about-me", PRIVATE)):
        command = ["bash", home / "plugin/hooks/si.sh", "note", topic, "--session", "seed"]
        reply = subprocess.run(command, input=f"Use {marker}.\n", text=True, capture_output=True,
                               env=env, cwd=root, check=True, timeout=10)
        require(reply.stdout.startswith("Saved:"), "Claude helper")
        path = rules / (topic + ".md")
        notes[path] = path.read_bytes()
    state = rules / "self-improve-state.md"
    check(root, OLD)
    require(not state.exists(), "unexpected bookkeeping")
    check(root, OLD, plugin=True)
    require(state.read_bytes().startswith(b"<!-- self-improve state:"), "missing bookkeeping")
    check(root, OLD)
    require(all(path.read_bytes() == data for path, data in notes.items()), "Claude note mutation")
