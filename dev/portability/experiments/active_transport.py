"""F66 Linux request test. Run active_transport.py with edd58cd/plugin."""
from hashlib import sha256
from http.server import HTTPServer
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import threading

from active_topics import CONTRACT, LOCAL, startup
from P2b_transport import Sink, require, session
from test_topic_budget import PINS, pinned

PERSONAL, PRIVATE, PROJECT, CHANGED = "opaljay", "rubyowl", "limewren", "silverfinch"


def hook():
    home = Path.home()
    work = Path.cwd()
    event = json.load(sys.stdin)
    require(home / ".codex" == Path(os.environ["CODEX_HOME"]) and
            work in (home / "empty", home / "sibling") and (home / "offline-fixture").is_file()
            and event["hook_event_name"] == "SessionStart" and event["source"] == "startup"
            and event["cwd"] == str(work), "wrong fixture")
    approvals = {("codex", str(home / "empty")): (home / "digest").read_text()}
    out, _ = startup("codex", "SessionStart", home / "settings.md", home, work, approvals)
    (home / "receipt").write_text(json.dumps([event["session_id"], out]))
    print(json.dumps(out))


def trial(home, server, source):
    work, cfg, tmp = home / "empty", home / ".codex", home / "tmp"
    hooks = home / "plugin/hooks"
    for path in (work, cfg, tmp, hooks):
        path.mkdir(parents=True)
    for name, digest in PINS.items():
        (hooks / name).write_bytes(pinned(source / "hooks" / name, digest))
    (home / "offline-fixture").touch()
    env = dict(PATH=os.environ["PATH"], HOME=str(home), USERPROFILE=str(home),
               CODEX_HOME=str(cfg), TMPDIR=str(tmp), NO_PROXY="127.0.0.1",
               GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null")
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
    cmd = shlex.join([sys.executable, "-B", str(Path(__file__).resolve()), "--hook"])
    handler = {"type": "command", "command": cmd}
    (cfg / "hooks.json").write_text(json.dumps({"hooks": {"SessionStart": [
        {"matcher": "startup", "hooks": [handler]}]}}))
    info = session(env, work, cmd, "untrusted", inspect_only=True)
    with conf.open("a") as out:
        out.write(f'\n[hooks.state.{json.dumps(info["key"])}]\n')
        out.write(f'trusted_hash = {json.dumps(info["currentHash"])}\n')

    sibling = home / "sibling"
    for root in (work, sibling):
        root.mkdir(exist_ok=True)
        subprocess.run(["git", "init", "-q"], cwd=root, env=env, check=True)
        (root / ".git/info/exclude").write_text("/" + LOCAL + "\n")

    def save(topic, marker, path):
        result = subprocess.run(["bash", hooks / "si.sh", "note", topic, "--session",
                                 "fixture"], input=f"Use {marker}.\n", cwd=work,
                                env=env, text=True, capture_output=True, check=True, timeout=10)
        require(result.stdout.startswith("Saved:"), "helper seed failed")
        return path.read_text().splitlines()[-1]

    rules = home / ".claude/rules"
    personal = save("ledger", PERSONAL, rules / "ledger.md")
    save("about-me", PRIVATE, rules / "about-me.md")
    path = work / LOCAL
    project = save("repo", PROJECT, path)
    original = path.read_bytes()
    (home / "digest").write_text(sha256(original).hexdigest())
    (sibling / LOCAL).write_bytes(original)
    seen = set()

    def snapshot():
        return {p: p.read_bytes() for p in [path, sibling / LOCAL, *rules.glob("*.md")]}

    def check(label, root, include=False, consent=True, notice=""):
        settings = "deliver_codex: yes\n" + ("active_topics_codex: yes\n" if consent else "")
        (home / "settings.md").write_text(settings)
        fields = dict(user=[["ledger.md", personal]], observations=[],
                      checkout=[["user", project]] if include else [], repository="")
        expected = CONTRACT + json.dumps(fields, separators=(",", ":")) if consent else ""
        receipt = home / "receipt"
        receipt.unlink(missing_ok=True)
        before = snapshot()
        server.calls = []
        _, tid, events = session(env, root, cmd, "trusted")
        require(tid and tid not in seen, "thread reused")
        seen.add(tid)
        run, = [e["params"] for e in events if e["method"] == "hook/completed"]
        detail = run["run"]
        require(run["threadId"] == tid and detail["eventName"] == "sessionStart"
                and detail["status"] == "completed" and snapshot() == before, "hook or store")
        warnings = [item["text"] for item in detail["entries"] if item["kind"] == "warning"]
        require(warnings == ([notice] if notice else []), "warning mismatch")
        wanted = {"systemMessage": notice} if notice else {}
        if expected:
            wanted["hookSpecificOutput"] = {"hookEventName": "SessionStart",
                                            "additionalContext": expected}
        require(json.loads(receipt.read_text()) == [tid, wanted], "wrong hook output")
        (route, headers, body), = server.calls
        require(route == "/v1/responses" and headers["thread-id"] == headers["session-id"] == tid,
                "wrong request")
        raw = json.dumps(body)
        dev = json.dumps([m for m in body["input"] if m.get("role") == "developer"])
        require(not any(p.is_file() and "hook_outputs" in p.parts for p in tmp.rglob("*")), "spill")
        if expected:
            exact = json.dumps(expected)[1:-1]
            require(raw.count(exact) == dev.count(exact) == 1, "inline mismatch")
        require(not notice or notice not in raw, "warning entered request")
        for marker in (PERSONAL, PRIVATE, PROJECT, CHANGED):
            require(raw.count(marker) == dev.count(marker) == expected.count(marker), "marker leak")
        print(label, "passed")

    check("approved", work, True)
    check("same bytes elsewhere", sibling)
    path.write_bytes(original.replace(PROJECT.encode(), CHANGED.encode()))
    check("changed", work, notice=LOCAL + " unavailable.")
    path.write_bytes(original)
    check("prior consent only", work, consent=False)
    check("restored", work, True)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--hook"]:
        hook()
    else:
        with HTTPServer(("127.0.0.1", 0), Sink) as server:
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                with tempfile.TemporaryDirectory() as folder:
                    trial(Path(folder).resolve(), server, Path(sys.argv[1]).resolve())
            finally:
                server.shutdown()
