"""One disposable native installation. See mac_shared.md. Never register in a real profile."""
import argparse
from contextlib import contextmanager, ExitStack
from http.server import ThreadingHTTPServer
import json
import os
from pathlib import Path
import select
import shlex
import subprocess
import sys
import tempfile
import threading

from claude_native import Messages, native, release_control
from copilot_history import ANSWER, Local, PROMPTS
from paired_checks import controls, pause_checks
from paired_start import WARNING
from shared_history import CONTRACT, LifecycleSink, NEW, OLD, PINS, PRIVATE, install_codex, pinned, require, session

HOSTS = ("codex", "copilot")
SCRIPT = Path(__file__).with_name("paired_start.py").resolve()


@contextmanager
def provider(handler):
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        server.calls, server.paths, server.requests, server.reply = [], [], [], "Done."
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            yield server
        finally:
            server.shutdown()
            worker.join()


@contextmanager
def editor_host(lab):
    (lab / "vscode-copilot/seen").mkdir(parents=True)
    (lab / "offline-fixture").touch()
    env = dict(PATH=os.environ["PATH"], NODE_PATH=os.environ["NODE_PATH"], HOME=str(lab),
               USERPROFILE=str(lab), TMPDIR=str(lab), GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1")
    with subprocess.Popen(["node", SCRIPT.with_name("vscode_providers.cjs"), "--turns"],
                          cwd=lab, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as proc:
        def receive():
            require(select.select([proc.stdout], [], [], 45)[0], "editor timeout")
            line = proc.stdout.readline()
            require(line, "editor closed")
            return line

        ids = set()

        def check(cwd, install, worktree, expected, *, duplicate=False, repeat=False, warn=False):
            log = lab / "vscode-copilot/events"
            log.write_text("")
            job = dict(folder=cwd.name, install=install, worktree=worktree, duplicate=duplicate, repeat=repeat, warn=warn)
            print(json.dumps(job), file=proc.stdin, flush=True)
            for _ in range(1 + repeat):
                verify(json.loads(receive()), expected, "VS Code")
            rows = [json.loads(s) for s in log.read_text().splitlines()]
            if install:
                starts = [row for row in rows if row[0] == "start"]
                prompts = [row for row in rows if row[0] == "prompt"]
                print("editor callbacks", len(starts), "startup", len(prompts), "prompt")
                require(len(starts) == 1 + duplicate and len(prompts) == 1 + repeat
                        and len(rows) == len(starts) + len(prompts), "editor callback counts")
                _, sid, folder, _ = starts[0]
                require(sid and sid not in ids and all(row[1:3] == [sid, folder] for row in rows)
                        and all(row[3] == 0 for row in prompts)
                        and sorted(row[3] for row in starts) == [0] * (len(starts) - 1) + [len(expected.encode())],
                        "editor hook receipts")
                ids.add(sid)
                require(Path(folder).parent == lab / "a.worktrees" if worktree else Path(folder) == cwd,
                        "editor cwd")
            else:
                require(not rows, "editor removal")
            print("VS Code", len(expected.encode()), "bytes", "worktree" if worktree else cwd.name)

        try:
            require(receive().strip() == "ready", "editor model unavailable")
            yield check
        finally:
            proc.stdin.close()
            require(proc.wait(timeout=25) == 0, "editor failure")


def verify(data, expected, host):
    raw = json.dumps(data)
    require(WARNING not in raw and "damaged.md" not in raw, host + " warning leaked")
    for text in (CONTRACT, OLD, NEW, PRIVATE, expected):
        if text:
            require(raw.count(json.dumps(text)[1:-1]) == expected.count(text),
                    host + " missing, stale or duplicate context")


def trial(lab, source, codex, copilot, editor, claude):
    home, a, b = lab / "shared", lab / "a", lab / "b"
    hooks = home / "plugin/hooks"
    for folder in (hooks, lab / ".codex", lab / "copilot/.copilot/hooks", lab / "codex/seen",
                   lab / "copilot/seen"):
        folder.mkdir(parents=True)
    (lab / "offline-fixture").touch()
    for name, digest in {**PINS, "si.sh": "3e19918315d97e2d8e1a3264ad0c451ebb8876cc"}.items():
        (hooks / name).write_bytes(pinned(source / "hooks" / name, digest))
    seed = dict(PATH="/usr/bin:/bin", HOME=str(home), USERPROFILE=str(home), TMPDIR=str(lab),
                GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null", SELF_IMPROVE_TODAY="2026-12-21")
    for root in (a, b):
        subprocess.run(["git", "init", "-q", root], env=seed, cwd=home, check=True)

    commands = {h: shlex.join([sys.executable, "-B", str(SCRIPT), h]) for h in HOSTS}
    env = install_codex(lab, a, codex, commands["codex"], ("codex-cli 0.179.0",))
    env.update(SI_PAIR=str(lab))
    cli = dict(seed, HOME=str(lab / "copilot"), USERPROFILE=str(lab / "copilot"), SI_PAIR=str(lab),
               PATH=os.environ["PATH"], COPILOT_HOME=str(lab / "copilot/.copilot"),
               COPILOT_CACHE_HOME=str(lab / "copilot/cache"), COPILOT_OFFLINE="true",
               COPILOT_AUTO_UPDATE="false", COPILOT_MODEL="fixture", COPILOT_PROVIDER_TYPE="openai",
               COPILOT_PROVIDER_WIRE_API="completions",
               COPILOT_PROVIDER_BASE_URL=f"http://127.0.0.1:{copilot.server_port}/v1")
    version = subprocess.check_output(["copilot", "--version"], cwd=a, env=cli, text=True, timeout=15)
    require("GitHub Copilot CLI 1.0.129." in version and "Offline mode is enabled" in version,
            "need offline CLI 1.0.129")
    registration = lab / "copilot/.copilot/hooks/paired.json"
    handler = dict(type="command", bash=commands["copilot"])
    registration.write_text(json.dumps(dict(version=1, hooks=dict(sessionStart=[handler]))))

    def helper(*args, line=""):
        return subprocess.run(["bash", hooks / "si.sh", *args], cwd=a, env=seed, input=line,
                              capture_output=True, text=True, check=True, timeout=10).stdout

    def edit(marker, *flags, topic="ledger"):
        nonlocal current
        status = helper("note", topic, "--session", "seed", *flags, line=f"Use {marker}.\n" if marker else "")
        require(status.startswith("Saved:" if marker else "Removed:"), "helper operation")
        if topic == "ledger":
            current = marker
        note = home / ".claude/rules" / (topic + ".md")
        if not marker:
            require(not note.exists(), "note remained")
            return ""
        row, = note.read_text().splitlines()[2:]
        require(marker in row, "wrong revision")
        fields = dict(user=[["ledger.md", row]], observations=[], checkout=[], repository="")
        return CONTRACT + json.dumps(fields, separators=(",", ":"))

    def snapshot():
        return {p: p.read_bytes() for p in home.rglob("*") if p.is_file()}

    def consent(host, enabled):
        (home / (host + ".md")).write_text(
            f"deliver_{host}: yes\nactive_topics_{host}: yes\n" if enabled else "")

    ids = set()

    def check(host, expected, cwd, removed, warn=False):
        log = lab / host / "events"
        log.write_text("")
        if host == "codex":
            def turn(send, until, events):
                send("thread/start", dict(cwd=str(cwd), sandbox="read-only", approvalPolicy="never"), 3)
                tid = until("id", 3)["result"]["thread"]["id"]
                send("turn/start", dict(threadId=tid, input=[dict(type="text", text=PROMPTS[0])]), 4)
                done = until("method", "turn/completed")["params"]
                require(done["threadId"] == tid and done["turn"]["status"] == "completed", "turn")
                return tid

            codex.requests.clear()
            tid = session(env, cwd, {} if removed else commands[host], "trusted", lifecycle=turn)
            (headers, body), = codex.requests
            require(headers["thread-id"] == headers["session-id"] == tid, "request identity")
            messages = [m for m in body["input"] if m.get("role") == "developer"]
        else:
            copilot.calls.clear()
            copilot.paths.clear()
            if not removed:
                (lab / host / "fresh-command").touch(exist_ok=False)
            result = subprocess.run(["copilot", "--trust-folder", "--no-auto-update", "-p", PROMPTS[0]],
                                    cwd=cwd, env=cli, capture_output=True, timeout=40)
            require(result.returncode == 0 and ANSWER.encode() in result.stdout, "Copilot command")
            require(copilot.paths == ["/v1/chat/completions"], "request count")
            messages, = copilot.calls
            body = copilot.last_body
            visible = [stream.count(WARNING.encode()) for stream in (result.stdout, result.stderr)]
            require(visible == [0, int(warn)], "CLI warning")
            if warn:
                print("Copilot warnings stdout/stderr", *visible)
        rows = [json.loads(line) for line in log.read_text().splitlines()]
        if removed:
            require(not rows, "hook remained")
        else:
            (sid, source_name, size), = rows
            require(sid not in ids and size == len(expected.encode()), "identity or size")
            ids.add(sid)
            require((source_name == "startup" and sid == "codex-" + tid) if host == "codex"
                    else source_name == "new" and sid.startswith("copilot-"), "source")
        for data in (messages, body):
            verify(data, expected, host)

    def omission(expected):
        damaged = home / ".claude/rules/damaged.md"
        damaged.write_bytes(b"<!-- managed by self-improve -->\n\xff")
        before = snapshot()
        check("copilot", expected, a, False, warn=True)
        if editor:
            editor(a, True, False, expected, warn=True)
        require(before == snapshot(), "warning changed store")
        damaged.unlink()

    def pair(label, expected, peer=None, cwd=a, removed=False):
        before = snapshot()
        if claude:
            claude(cwd, current)
        check("codex", expected, cwd, removed)
        check("copilot", expected if peer is None else peer, cwd, removed)
        if editor:
            editor(cwd, not removed, False, expected if peer is None else peer)
        require(snapshot() == before, "reader changed store")
        print(label, "Codex", len(expected.encode()), "Copilot", len((expected if peer is None else peer).encode()))

    current = ""
    edit(PRIVATE, topic="about-me")
    original = edit(OLD)
    if editor:
        editor(a, False, False, "")
    pair("no consent", "")
    consent("codex", True)
    pair("Codex only", original, "")
    consent("copilot", True)
    if editor:
        editor(a, True, False, "")  # CLI permission alone cannot authorize the editor.
        (home / "vscode-copilot.md").write_bytes((home / "copilot.md").read_bytes())
        editor(a, True, True, "")
    pair("both", original)
    omission(original)
    if editor:
        before = snapshot()
        editor(a, True, False, original, repeat=True)
        editor(a, True, False, original, duplicate=True)
        require(before == snapshot(), "editor changed store")
        policy = home / "vscode-copilot.md"
        policy.unlink()
        editor(a, True, False, "")
        policy.write_bytes((home / "copilot.md").read_bytes())
        pause_checks(lab, helper)
    controls(lab, helper, SCRIPT, env, original)
    pair("sibling", "", cwd=b)
    changed = edit(NEW, "--replace", OLD)
    pair("corrected", changed)
    consent("codex", False)
    pair("Copilot only", "", changed)
    consent("codex", True)
    require(edit(OLD, "--replace", NEW) == original, "reversal")
    pair("restored", original)
    pair("removed", edit("", "--remove", OLD))
    omission("")
    edit(NEW)
    registration.unlink()
    (lab / ".codex/hooks.json").unlink()
    pair("uninstalled with note present", "", removed=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plugin", type=Path)
    parser.add_argument("--vscode", action="store_true")
    parser.add_argument("--claude", type=Path, help="isolated Mac Claude Code executable")
    args = parser.parse_args()
    with ExitStack() as stack:
        folder = stack.enter_context(tempfile.TemporaryDirectory(
            prefix="si-paired.", dir="/private/tmp" if args.vscode or args.claude else None))
        lab = Path(folder).resolve()
        editor = stack.enter_context(editor_host(lab)) if args.vscode else None
        claude = None
        if args.claude:
            server = stack.enter_context(provider(Messages))
            release_control(lab / "release", args.claude.resolve(), server)
            claude = native(lab, args.claude.resolve(), server)
        with provider(LifecycleSink) as codex, provider(Local) as copilot:
            trial(lab, args.plugin.resolve(), codex, copilot, editor, claude)
