"""Run pending_cycle.py with the plugin directory from edd58cd."""
from collections import Counter
from itertools import product
from pathlib import Path
import subprocess
import sys
import tempfile

from pending_pause import NEW, OLD, complete, note_args, pending
from test_topic_budget import PINS, pinned, require


def trial(home, source, host, topic, replace, case):
    work = home / "work"
    work.mkdir()
    hooks = home / "plugin/hooks"
    hooks.mkdir(parents=True)
    for name, digest in PINS.items():
        (hooks / name).write_bytes(pinned(source / "hooks" / name, digest))
    helper = hooks / "si.sh"
    env = dict(PATH="/usr/bin:/bin", HOME=str(home), USERPROFILE=str(home), TMPDIR=str(home),
               SELF_IMPROVE_TODAY="2026-12-18", GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null")
    opts = dict(cwd=work, env=env, text=True)
    subprocess.run(["git", "init", "-q"], **opts, check=True)

    def run(*args, value=""):
        return subprocess.run(["bash", helper, *args], **opts, input=value + "\n",
                              capture_output=True, check=True, timeout=10).stdout

    def args(label):
        key = "sessionId" if label == "copilot" else "session_id"
        cmd = note_args(label, {key: "shared", "cwd": str(work)})
        cmd[1] = topic
        return cmd

    cmd = args(host)
    peer = args("codex" if host == "copilot" else "copilot")[-1]
    sid = cmd[-1]
    require(peer != sid and run(*cmd, value=OLD).startswith("Saved:"), "seed or identity")
    if replace:
        cmd.extend(["--replace", OLD])
    personal = home / ".claude/rules/conventions.md"
    local = work / "CLAUDE.local.md"
    note, other = (local, personal) if topic == "repo" else (personal, local)
    state = home / ".claude/self-improve"
    log = state / "log.md"

    def snapshot():
        require(not other.exists() and not (state / "note.lock").exists(), "destination or lock")
        return note.read_bytes(), log.read_bytes()

    before = snapshot()
    transition = peer if case == "peer" else sid
    with pending([helper, *cmd], opts, home / "trace") as writer:
        answer = run("pause", transition)
        require(answer.startswith("Saving paused") and "may still" not in answer, "pause")
        if case != "held":
            require(run("resume", transition).startswith("Saving resumed."), "resume")
        require(snapshot() == before, "transition wrote notes")
        reply = complete(writer, NEW)
    saved = reply.startswith("Saved:")
    if not saved:
        require(reply.startswith("Not saved:") and "Saved:" not in reply and snapshot() == before,
                "unclean refusal")
        if case == "held":
            require("saving is paused" in reply and run("resume", sid).startswith("Saving resumed."),
                    "pause refusal")
        require(run(*cmd, value=NEW).startswith("Saved:"), "fresh save")
    require(case == "cycle" or saved == (case == "peer"), "control failed")
    prior, history = before
    current, updated = snapshot()
    row = prior.splitlines(keepends=True)[-1]
    require(OLD.encode() in row, "seed row")
    replacement = row.replace(OLD.encode(), NEW.encode())
    expected = prior.replace(row, replacement) if replace else prior + replacement
    require(current == expected and updated.startswith(history), "wrong note or history")
    entry, = updated[len(history):].splitlines()
    require(entry.count(NEW.encode()) == 1 and entry.count(OLD.encode()) == int(replace),
            "wrong log entry")
    return case, "saved" if saved else "refused"


if __name__ == "__main__":
    counts = Counter()
    for params in product(("codex", "copilot"), ("conventions", "repo"), (False, True),
                          ("held", "cycle", "peer")):
        with tempfile.TemporaryDirectory(prefix="pending cycle ") as folder:
            counts[trial(Path(folder), Path(sys.argv[1]).resolve(), *params)] += 1
    for (case, result), number in sorted(counts.items()):
        print(case, result, number)
