"""Negative controls with synthetic events for the paired driver. No host started here."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
import subprocess
import sys
import time
from unittest.mock import patch

from active_topics import CONTRACT
from P2b_transport import require
from paired_start import read, startup


def pause_checks(lab, helper):
    paused = lab / "shared/.claude/self-improve/paused"
    prefix = "vscode-copilot-"
    limit = prefix + "x" * (80 - len(prefix))

    def delivered(sid):
        try:
            return bool(read(lab, "copilot", sid, lab / "a", adapter="vscode-copilot"))
        except (OSError, ValueError):
            return False

    require(helper("pause", limit).startswith("Saving paused"), "editor pause")
    require(not delivered(limit + "x") and not delivered(limit), "truncated session alias")
    require(delivered(prefix + "other"), "paused unrelated ID")
    require(helper("resume", limit).startswith("Saving resumed") and delivered(limit), "editor resume")
    marker = paused / (prefix + "invalid")
    for data in (b"resumed yesterday\n", b"resumed 2026-02-30\n", b"resumed 2026-12-21\npaused 2026-12-21\n"):
        marker.write_bytes(data)
        require(not delivered(marker.name), "ambiguous resume")
    marker.unlink()
    os.link(paused / limit, marker)
    require(not delivered(marker.name), "linked resume")
    marker.unlink()
    os.mkfifo(marker)
    require(not delivered(marker.name), "special resume")
    marker.unlink()
    require(delivered(marker.name), "invalid controls consumed receipt")
    print("editor ID length, pause, peer, resume and malformed marker controls passed")


def controls(lab, helper, script, env, original):
    state = lab / "shared/.claude/self-improve"
    policy = lab / "shared/codex.md"
    rules = lab / "shared/.claude/rules"
    work = lab / "a"
    expected = {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": original}}

    def call(sid, **changes):
        event = dict(session_id=sid, source="startup", hook_event_name="SessionStart", cwd=str(work),
                     transcript_path="fixture", permission_mode="fixture", model="fixture")
        event.update(changes)
        result = subprocess.run([sys.executable, "-B", script, "codex"], input=json.dumps(event),
                                text=True, cwd=work, env=env, capture_output=True, check=True, timeout=10)
        require(not result.stderr, "unexpected command diagnostics")
        return json.loads(result.stdout)

    for change in (dict(source="fork"), dict(source="resume"), dict(session_id="../a"),
                   dict(cwd=str(lab / "b")), dict(sessionId="conflict"), dict(model=None)):
        require(call("reject", **change) == {}, "invalid event")
    on = policy.read_bytes()
    policy.write_bytes(on + on)
    require(call("deny") == {}, "ambiguous consent")
    policy.write_bytes(on)
    lock = state / "note.lock"
    def replace_lock(*args):
        result = startup(*args)
        lock.rename(state / "previous.lock")
        lock.mkdir()
        return result

    with patch("paired_start.startup", replace_lock):
        require(not read(lab, "codex", "codex-replaced", work) and lock.is_dir(), "lost lock")
    lock.rmdir()
    (state / "previous.lock").rmdir()
    require(call("replaced") == expected, "lost lock consumed receipt")

    # Stop a separate reader after acquisition, before it can clean up.
    crash = """
import os, paired_start
from pathlib import Path
lab = Path(os.environ["SI_PAIR"])
paired_start.startup = lambda *args: os._exit(77)
paired_start.read(lab, "codex", "codex-crash", lab / "a")
"""
    result = subprocess.run([sys.executable, "-Bc", crash], env=env, cwd=script.parent, timeout=10)
    require(result.returncode == 77 and lock.is_dir(), "no abandoned lock")
    require(call("crash") == {} and lock.is_dir(), "held lock")
    old = time.time() - 180
    os.utime(lock, (old, old))
    require(call("crash") == {} and lock.is_dir(), "reader stole old lock")
    require(helper("pause", "codex-recovery").startswith("Saving paused") and not lock.exists(),
            "helper recovery")
    require(call("crash") == expected, "failed retry after recovery")
    print("replaced lock and crashed reader recovery passed")
    require(helper("pause", "codex-deny").startswith("Saving paused"), "pause")
    require(call("deny") == {} and call("peer") == expected, "paused or peer")
    require(helper("resume", "codex-deny").startswith("Saving resumed"), "resume")
    require(call("deny") == expected, "resume did not restore eligibility")
    with ThreadPoolExecutor(6) as pool:
        actual = list(pool.map(call, ["same"] * 3 + ["one", "two", "three"]))
        require(actual[:3].count(expected) == 1 and actual[:3].count({}) == 2, "duplicate")
        require(actual[3:] == [expected] * 3, "lost independent session")
    require(not lock.exists() and all(not p.read_bytes() for p in (lab / "codex/seen").iterdir()),
            "lock or receipt leak")
    print("malformed input, pause, lock, duplicate and independent session controls passed")

    extra = rules / "extra.md"
    header = b"<!-- managed by self-improve -->\n# extra: how we use it\n"
    for case in ("ordinary", "large", "malformed", "unavailable"):
        if case == "large":
            extra.write_bytes(header + b"".join(
                f"- Fixture {i:04}. (2026-12, told by user)\n".encode() for i in range(1500)))
        elif case == "malformed":
            extra.write_bytes(header + b"\xff")
        elif case == "unavailable":
            extra.unlink()
            extra.symlink_to("missing")
        start = time.perf_counter()
        reply = call(case)
        elapsed = time.perf_counter() - start
        frame = reply["hookSpecificOutput"]["additionalContext"]
        size = len(frame.encode())
        if case == "large":
            rows = json.loads(frame.removeprefix(CONTRACT))["user"]
            require(8000 <= size <= 8192 and all(row.endswith(", told by user)") for _, row in rows)
                    and "skipped" in reply["systemMessage"], "budget")
        else:
            require(frame == original and (case == "ordinary" or "unavailable" in reply["systemMessage"]),
                    "partial store")
        print(case, size, "bytes", round(elapsed * 1000), "ms including process start")
    extra.unlink()
