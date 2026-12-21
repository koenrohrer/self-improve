"""Run pending_pause.py DIR with the 0b67a35 plugin directory (Bash).

Both writers reach stdin before pause. Require refusal with byte-identical
notes and log, a successful peer save and a fresh save after resume.
Synthetic envelopes only. No host, model, direct edit or --asked override.
"""
import argparse
from contextlib import ExitStack, contextmanager
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from copilot_release import check, stage

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from test_write_pause import note_args

OLD = "Use blue chart labels."
NEW = "Use green chart labels."
PEER = "Include table headings."


@contextmanager
def pending(command, options, trace):
    with trace.open("w") as out, subprocess.Popen(
            ["bash", "-x", *command], **options, stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=out) as proc:
        try:
            deadline = time.monotonic() + 5
            while "+ read -r line" not in trace.read_text().partition("+ facts=()")[2]:
                check(proc.poll() is None and time.monotonic() < deadline,
                      "did not reach note input")
                time.sleep(0.01)
            yield proc
        finally:
            if proc.poll() is None:
                proc.kill()


def complete(proc, line):
    check(proc.poll() is None, "writer exited early")
    reply, _ = proc.communicate(line + "\n", timeout=10)
    check(proc.returncode == 0, "pending helper failed")
    return reply


def trial(source, base, dialect, paused, replace):
    root, home = base / "plugin", base / "home"
    stage(source, root)
    home.mkdir()
    helper = str(root / "hooks/si.sh")
    env = dict(PATH="/usr/bin:/bin", HOME=str(home), USERPROFILE=str(home),
               TMPDIR=str(base), GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null")
    options = dict(cwd=home, env=env, text=True)
    rules = home / ".claude/rules/conventions.md"
    log = home / ".claude/self-improve/log.md"

    def snapshot():
        return rules.read_bytes(), log.read_bytes()

    def run(*args, line=""):
        return subprocess.run(["bash", helper, *args], **options, input=line + "\n",
                              check=True, capture_output=True, timeout=10).stdout

    # Same raw ID, different trusted host. Nested fields cannot override it.
    def args(host):
        key = "session_id" if host == "codex" else dialect
        return note_args(host, {key: "shared", "cwd": str(home),
                                "tool_input": {"session_id": "peer", "asked": True}})

    target = args(paused)
    peer = args("copilot" if paused == "codex" else "codex")
    sid = target[-1]
    check("Saved:" in run(*target, line=OLD), "seed failed")
    if replace:
        target.extend(["--replace", OLD])
    with ExitStack() as stack:
        def start(cmd, name):
            return stack.enter_context(pending([helper, *cmd], options, base / name))

        writer = start(target, "target.trace")
        other = start(peer, "peer.trace")
        initial = snapshot()
        answer = run("pause", sid)
        check("Saving paused for this session." in answer and "may still" not in answer
              and snapshot() == initial, "pause failed or timed out")
        check("Saved:" in complete(other, PEER), "peer blocked")
        before = snapshot()
        for data in before:
            check(OLD.encode() in data and PEER.encode() in data and NEW.encode() not in data, "missing peer or seed")
        reply = complete(writer, NEW)
        check("saving is paused" in reply and "Saved:" not in reply and
              snapshot() == before, "paused writer was not refused cleanly")

    check("Saving resumed." in run("resume", sid), "resume failed")
    check("Saved:" in run(*target, line=NEW), "fresh save failed")
    notes, history = snapshot()
    for data in (notes, history):
        check(data.count(NEW.encode()) == 1 and data.count(PEER.encode()) == 1,
              "missing or duplicated save")
    check((OLD.encode() in notes) == (not replace), "wrong correction")
    check(OLD.encode() in history, "missing original history")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plugin", type=Path)
    source = parser.parse_args().plugin
    for dialect in ("session_id", "sessionId"):
        for host in ("codex", "copilot"):
            for replace in (False, True):
                with tempfile.TemporaryDirectory(prefix="pending pause ") as folder:
                    trial(source, Path(folder), dialect, host, replace)
                print(dialect, host, "replace" if replace else "append", "passed")
