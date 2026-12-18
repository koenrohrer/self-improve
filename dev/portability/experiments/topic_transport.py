"""Native Codex startup, synthetic multi-topic fixtures only. See topic_transport.md."""
from http.server import HTTPServer
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import threading

import topic_budget as adapter
from P2b_transport import Sink, require, session
from test_topic_budget import PINS, W, C, A, pinned

MARKERS = ("stylelark", "styleend", "clockjay", "convwren", "aboutowl")


def hook(cap):
    home = Path.home()
    event = json.load(sys.stdin)
    require(home / ".codex" == Path(os.environ["CODEX_HOME"]) and
            Path.cwd() == home / "empty" and (home / "offline-fixture").is_file()
            and event["hook_event_name"] == "SessionStart" and event["source"] == "startup"
            and event["cwd"] == str(Path.cwd()) and cap in (4096, 8192), "wrong fixture")
    adapter.LIMIT = cap
    out, _ = adapter.startup("codex", "SessionStart", home / "settings.md", home)
    with (home / "receipt").open("x") as receipt:
        json.dump([event["session_id"], out], receipt)
    print(json.dumps(out, ensure_ascii=False))


def frame(users, found):
    fields = {"user": users, "observations": found, "repository": ""}
    return adapter.LABEL + json.dumps(fields, ensure_ascii=False, separators=(",", ":"))


def trial(home, server, source, constrained, cap, seen):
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
    cmd = shlex.join([sys.executable, "-B", str(Path(__file__).resolve()), "--hook", str(cap)])
    handler = {"type": "command", "command": cmd}
    if constrained:
        handler["additionalContextLimit"] = 1500
    (cfg / "hooks.json").write_text(json.dumps({"hooks": {"SessionStart": [
        {"matcher": "startup", "hooks": [handler]}]}}))
    info = session(env, work, cmd, "untrusted", inspect_only=True)
    with conf.open("a") as out:
        out.write(f'\n[hooks.state.{json.dumps(info["key"])}]\n')
        out.write(f'trusted_hash = {json.dumps(info["currentHash"])}\n')

    def save(topic, value, *flags):
        result = subprocess.run(["bash", hooks / "si.sh", "note", topic, "--session",
                                 "fixture", *flags], input=value + "\n", cwd=work,
                                env=env, text=True, capture_output=True, check=True, timeout=10)
        require(result.stdout.startswith("Saved:"), "helper seed failed")
        return (home / ".claude/rules" / (topic + ".md")).read_text().splitlines()[-1]

    style = save(W, "stylelark styleend")
    observed = save(W, "The clockjay is local.", "--found", "inspect clock.md")
    conv = save(C, "Use convwren except on drafts.")
    about = save(A, "Prefer aboutowl.")
    users = [[W, style], [C, conv], [A, about]]
    count, extra = divmod(8192 - len(frame(users, []).encode()), 3)
    users[0][1] = style.replace("stylelark", "stylelark" + "茶" * count + "x" * extra)
    path = home / ".claude/rules/working-style.md"
    path.write_text(path.read_text().replace(style, users[0][1]))
    require(len(frame(users, []).encode()) == 8192, "fixture size")

    def snapshot():
        return {p: p.read_bytes() for p in (home / ".claude").rglob("*") if p.is_file()}

    def check(label, consent, expected, notice="", spill=False):
        (home / "settings.md").write_text(consent)
        receipt = home / "receipt"
        receipt.unlink(missing_ok=True)
        before = snapshot()
        server.calls = []
        _, tid, events = session(env, work, cmd, "trusted")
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
        files = [p for p in tmp.rglob("*") if "hook_outputs" in p.parts and p.is_file()]
        require(len(files) == int(spill) and ("hook_outputs/" in dev) == spill, "spill mismatch")
        if spill:
            require(files[0].read_bytes() == expected.encode(), "wrong spill")
        if expected:
            exact = json.dumps(expected)[1:-1]
            require(raw.count(exact) == dev.count(exact) == int(not spill), "inline mismatch")
        require(not notice or notice not in raw, "warning entered request")
        for marker in MARKERS:
            if marker not in expected:
                require(marker not in raw, "excluded marker leaked")
            elif not spill:
                require(raw.count(marker) == dev.count(marker) == 1, "marker misplaced")
        print(label, len(expected.encode()), "preview and file" if spill else "inline" if expected else "empty")

    consent = "deliver_codex: yes\n"
    if cap == 8192:
        check("constrained" if constrained else "default", consent + "about_me_codex: yes\n",
              frame(users, []), "working-style loaded 1, skipped 1 (lines 4).", constrained)
    else:
        notice = "working-style loaded 1, skipped 1 (lines 3)."
        check("smaller cap", consent + "about_me_codex: yes\n", frame(users[1:], [[W, observed]]), notice)
        check("about revoked", consent, frame(users[1:2], [[W, observed]]), notice)
        check("disabled", "deliver_codex: no\n", "")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--hook"]:
        hook(int(sys.argv[2]))
    else:
        source = Path(sys.argv[1]).resolve()
        seen = set()
        with HTTPServer(("127.0.0.1", 0), Sink) as server:
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                for constrained, cap in ((False, 8192), (True, 8192), (True, 4096)):
                    with tempfile.TemporaryDirectory() as folder:
                        trial(Path(folder), server, source, constrained, cap, seen)
            finally:
                server.shutdown()
