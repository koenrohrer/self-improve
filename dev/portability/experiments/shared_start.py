"""Disposable VS Code command contract only. Never install this fixture."""
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

from P2b_copilot import DIALECTS, event_status, prompt_input, unique_fields
from active_topics import startup


def route(args, profile, cwd, data):
    if len(args) != 2 or not isinstance(data, dict):
        return {}
    host, dialect = args
    lab = profile.parent
    if (host not in ("codex", "copilot") or profile != lab / host
            or cwd not in (lab / "a", lab / "b")
            or not (lab / "offline-fixture").is_file()):
        return {}
    if host == "copilot":
        if dialect not in DIALECTS or event_status(dialect, data, str(cwd)) != "eligible":
            return {}
        prompt_key = "initialPrompt" if dialect == "sessionStart" else "initial_prompt"
        if not isinstance(data.get(prompt_key, ""), str):
            return {}
        event = "sessionStart"
    else:
        event = "SessionStart"
        if (dialect != event or data.get("hook_event_name") != event
                or data.get("source") != "startup" or data.get("cwd") != str(cwd)
                or set(data) != {"session_id", "hook_event_name", "source", "cwd"}):
            return {}
    sid = prompt_input(host, dict(data, prompt=""))["session_id"]
    # Neither event nor workspace selects the store, policy or approval map.
    home = lab / "shared"
    settings = home / "editor-settings"
    policy = settings.read_bytes()
    key = "vscode_" + host
    entries = [line for line in policy.decode().splitlines() if line.strip().lower().startswith(key)]
    if entries != [key + ": yes"]:
        return {}
    lock = home / ".claude/self-improve/note.lock"

    def busy():
        try:
            lock.lstat()
        except FileNotFoundError:
            return False
        return True

    if busy():
        return {}
    result, _ = startup(host, event, settings, home, cwd, {})
    if not result or busy() or settings.read_bytes() != policy:
        return {}
    # One claim across workspaces and spellings. A crash after claiming can
    # lose delivery. No retries or cleanup outside the disposable profile.
    receipt = profile / "seen" / sha256(sid.encode()).hexdigest()
    try:
        receipt.touch(mode=0o600, exist_ok=False)
    except FileExistsError:
        return {}
    return result


if __name__ == "__main__":
    try:
        if os.environ.get("SI_EDITOR_FIXTURE") != "1":
            raise ValueError("fixture only")
        output = route(sys.argv[1:], Path.home(), Path.cwd(),
                       json.load(sys.stdin, object_pairs_hook=unique_fields))
    except (OSError, ValueError, RecursionError):
        output = {}
    print(json.dumps(output, ensure_ascii=False))
