"""python3 -B test_shared_start.py /path/to/edd58cd/plugin"""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from active_topics import CONTRACT
from P2b_registration import payload
from test_topic_budget import PINS, pinned, require

SCRIPT = Path(__file__).resolve().with_name("shared_start.py")
ROUTES = (("codex", "SessionStart"), ("copilot", "sessionStart"), ("copilot", "SessionStart"))
BASE = "deliver_codex: yes\nactive_topics_codex: yes\ndeliver_copilot: yes\nactive_topics_copilot: yes\n"
ON = BASE + "vscode_codex: yes\nvscode_copilot: yes\n"


def trial(lab, source):
    shared, a, b = lab / "shared", lab / "a", lab / "b"
    hooks = shared / "plugin/hooks"
    for directory in (hooks, a, b, lab / "codex/seen", lab / "copilot/seen"):
        directory.mkdir(parents=True)
    (lab / "offline-fixture").touch()
    for name, digest in PINS.items():
        (hooks / name).write_bytes(pinned(source / "hooks" / name, digest))
    policy = shared / "editor-settings"
    note = shared / ".claude/rules/ledger.md"

    def run(home, cmd, data, cwd=a):
        env = dict(HOME=str(home), USERPROFILE=str(home), PATH="/usr/bin:/bin",
                   TMPDIR=str(lab), GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null",
                   SELF_IMPROVE_TODAY="2026-12-21", SI_EDITOR_FIXTURE="1", PYTHONUTF8="1")
        result = subprocess.run(cmd, cwd=cwd, env=env, input=data, text=True,
                                capture_output=True, check=True, timeout=10)
        require(not result.stderr, "unexpected diagnostics")
        return result.stdout

    def save(topic, value, *flags):
        reply = run(shared, ["bash", hooks / "si.sh", "note", topic, "--session",
                             "seed", *flags], value + "\n")
        require(reply.startswith("Removed:" if "--remove" in flags else "Saved:"), "seed failed")

    def command(route, number, cwd=a, source="startup", fault=""):
        host, dialect = route
        data = payload(dialect, cwd, source, number)
        if host == "codex":
            del data["timestamp"]
        if fault == "identity":
            data.update(sessionId="xx", session_id="xx")
        if fault == "cwd":
            data["cwd"] = str(b)
        if fault == "root":
            data["store"] = str(b)
        if fault == "prompt":
            dialect = "UserPromptSubmit" if host == "codex" else "userPromptSubmitted"
        raw = json.dumps(data)
        if fault == "duplicate":
            raw = '{"source":"resume",' + raw[1:]
        reply = run(lab / host, [sys.executable, "-B", SCRIPT, host, dialect], raw, cwd)
        require(len(reply.splitlines()) == 1, "extra output")
        return json.loads(reply)

    def expected(route):
        if not note.exists():
            return {"systemMessage": "No personal lines loaded."} if route[0] == "codex" else {}
        row, = note.read_text().splitlines()[2:]
        fields = dict(user=[["ledger.md", row]], observations=[], checkout=[], repository="")
        frame = CONTRACT + json.dumps(fields, ensure_ascii=False, separators=(",", ":"))
        if route[0] == "codex":
            return {"hookSpecificOutput": dict(hookEventName="SessionStart", additionalContext=frame)}
        return {"additionalContext": frame}

    def snapshot():
        return {p: p.read_bytes() for p in shared.rglob("*") if p.is_file()}

    def compare(number):
        before = snapshot()
        for i, route in enumerate(ROUTES):
            sid = number + int(i == 2)
            require(command(route, sid) == expected(route), "fresh selection")
            require(command(route, sid, b) == {}, "duplicate in sibling")
        require(snapshot() == before, "reader changed shared state")

    old, new = "Use café labels.", "Use green labels."
    save("about-me", "Keep private.")
    save("ledger", old)
    policy.write_text(BASE)
    for route in ROUTES:
        require(command(route, 1) == {}, "old consent")
    policy.write_text(ON)
    compare(1)
    save("ledger", new, "--replace", old)
    require(new in note.read_text() and old not in note.read_text(), "replacement")
    for route in ROUTES:
        require(command(route, 1) == {}, "redelivery after correction")
        for fault in ("identity", "cwd", "root", "duplicate"):
            require(command(route, 10, fault=fault) == {}, "event confusion")
        for source_name in ("new", "resume", "fork", "compact"):
            require(command(route, 10, source=source_name) == {}, "history")
        for turn in range(10):
            require(command(route, 20 + turn, fault="prompt") == {}, "prompt delivery")
    compare(10)
    save("ledger", old, "--replace", new)
    require(old in note.read_text() and new not in note.read_text(), "reversal")
    compare(40)
    lock = shared / ".claude/self-improve/note.lock"
    lock.mkdir()
    for route in ROUTES:
        require(command(route, 50) == {}, "visible lock")
    lock.rmdir()
    policy.write_text(ON.replace("vscode_copilot: yes", "vscode_copilot: no"))
    require(command(ROUTES[1], 50) == {} and command(ROUTES[0], 50) == expected(ROUTES[0]),
            "host revocation")
    policy.write_text(ON)
    with ThreadPoolExecutor(2) as pool:
        for pair in ((ROUTES[0], ROUTES[0]), ROUTES[1:]):
            replies = list(pool.map(lambda r: command(r, 60), pair))
            require(replies.count({}) == replies.count(expected(pair[0])) == 1, "duplicate race")
    size = len(expected(ROUTES[1])["additionalContext"].encode())
    save("ledger", "", "--remove", old)
    require(not note.exists(), "removal")
    compare(70)
    for host in ("codex", "copilot"):
        require(all(p.parent.name == "seen" and not p.read_bytes()
                    for p in (lab / host).rglob("*") if p.is_file()), "profile copy")
    require(not any(a.iterdir()) and not any(b.iterdir()), "workspace copy")
    print("three synthetic routes passed,", size, "context bytes at startup, zero on ten prompts each")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="editor sync ") as tmp:
        trial(Path(tmp).resolve(), Path(sys.argv[1]).resolve())
