"""Read-only subprocess for paired_hosts.py disposable installations only."""
from datetime import date
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import time

from active_topics import read as read_file, startup
from P2b_copilot import prompt_input, unique_fields


WARNING = "Self-improve could not load some notes."


def emit(out, copilot):
    warning = copilot and out.pop("systemMessage", None)
    print(json.dumps(out))
    if warning:
        print(WARNING, file=sys.stderr)
        sys.exit(2)


def identity(host, event, cwd):
    if not isinstance(event, dict) or event.get("cwd") != str(cwd):
        raise ValueError("workspace")
    if host == "codex":
        keys = {"cwd", "session_id", "source", "hook_event_name", "model",
                "permission_mode", "transcript_path"}
        if (set(event) != keys or not all(isinstance(v, str) for v in event.values())
                or event["hook_event_name"] != "SessionStart" or event["source"] != "startup"):
            raise ValueError("Codex startup")
    elif host == "copilot":
        # Only the driver launches this hook, with -p, no history and a local provider.
        if (set(event) != {"cwd", "sessionId", "source", "initialPrompt", "timestamp"}
                or event["source"] != "new" or event["initialPrompt"] != "FixtureMaple00."
                or type(event["timestamp"]) is not int):
            raise ValueError("Copilot diagnostic")
    return prompt_input(host, dict(event, prompt=""))["session_id"]


def read(lab, host, sid, cwd, *, adapter=None):
    home = lab / "shared"
    adapter = adapter or host
    settings = home / (adapter + ".md")
    state = home / ".claude/self-improve"
    lock = state / "note.lock"
    paused = state / "paused" / sid
    policy = f"deliver_{host}: yes\nactive_topics_{host}: yes\n".encode()

    # si.sh truncates the complete session ID, including the editor prefix.
    if cwd != lab / "a" or len(sid) > 80:
        return {}

    def allowed():
        if any(path.is_symlink() for path in (home, state.parent, state, paused.parent)):
            return False
        if read_file(None, settings, False)[1] != policy:
            return False
        try:
            marker = read_file(None, paused, False)[1]
        except FileNotFoundError:
            return True
        if not marker.startswith(b"resumed "):
            return False
        day = date.fromisoformat(marker[8:18].decode("ascii"))
        return marker == f"resumed {day}\n".encode()

    if not allowed():
        return {}
    # Short overlapping reads may queue. Never steal a writer's lock.
    deadline = time.monotonic() + 0.5
    while True:
        try:
            lock.mkdir(mode=0o700)
            break
        except FileExistsError:
            if time.monotonic() >= deadline:
                return {}
            time.sleep(0.01)
    acquired = lock.lstat()

    def owned():
        try:
            return os.path.samestat(acquired, lock.lstat())
        except FileNotFoundError:
            return False

    try:
        event = "SessionStart" if host == "codex" else "sessionStart"
        out, notice = startup(host, event, settings, home, cwd, {})
        if host == "copilot" and notice and notice != "No personal lines loaded.":
            out["systemMessage"] = WARNING
        if not out or not allowed() or not owned():
            return {}
        receipt = lab / adapter / "seen" / sha256(sid.encode()).hexdigest()
        receipt.touch(mode=0o600, exist_ok=False)
        return out
    finally:
        if owned():
            lock.rmdir()


def hook(host):
    profile, cwd = Path.home(), Path.cwd()
    lab = profile.parent
    if (host not in ("codex", "copilot") or profile != lab / host
            or not (lab / "offline-fixture").is_file() or cwd not in (lab / "a", lab / "b")
            or os.getenv("SI_PAIR") != str(lab)):
        return {}
    event = json.load(sys.stdin, object_pairs_hook=unique_fields)
    sid = identity(host, event, cwd)
    # 1.0.129 strips COPILOT_OFFLINE from command environments.
    # The parent verifies offline mode before creating this one-use permit.
    if host == "copilot":
        if os.getenv("COPILOT_PROJECT_DIR") != str(cwd):
            return {}
        (profile / "fresh-command").unlink()
    try:
        out = read(lab, host, sid, cwd)
    except (OSError, ValueError):
        out = {}
    frame = out.get("hookSpecificOutput", out).get("additionalContext", "")
    with (profile / "events").open("a") as log:
        print(json.dumps([sid, event["source"], len(frame.encode())]), file=log)
    return out


if __name__ == "__main__":
    try:
        result = hook(sys.argv[1])
    except (OSError, ValueError, RecursionError):
        result = {}
    emit(result, sys.argv[1:] == ["copilot"])
