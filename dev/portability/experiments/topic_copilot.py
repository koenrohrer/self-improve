"""Disposable command and local preview only. See topic_copilot.md."""
import json
import os
from pathlib import Path
import sys

from P2b_copilot import DIALECTS, event_status, unique_fields
from topic_budget import LABEL, startup


def command(args):
    home = Path.home()
    cwd = Path.cwd()
    preview = args == ["--preview"]
    invalid = "Preview unavailable." if preview else {}
    if (cwd != home / "empty" or not (home / "offline-fixture").is_file()
            or os.environ.get("COPILOT_HOME") != str(home / ".copilot")):
        return invalid
    if not preview:
        if len(args) != 2 or args[0] != "--hook" or args[1] not in DIALECTS:
            return {}
        event = json.load(sys.stdin, object_pairs_hook=unique_fields)
        if event_status(args[1], event, str(cwd)) != "eligible":
            return {}
    out, notice = startup("copilot", "sessionStart", home / "settings.md", home)
    if not preview:
        return out
    if not out and not notice:
        return "Preview unavailable."
    count = 0
    if out:
        fields = json.loads(out["additionalContext"].removeprefix(LABEL))
        count = len(fields["user"]) + len(fields["observations"])
    return f"Fresh startup preview. Personal lines selected: {count}. {notice}".strip()


if __name__ == "__main__":
    try:
        result = command(sys.argv[1:])
    except (ValueError, OSError, RecursionError):
        result = "Preview unavailable." if sys.argv[1:] == ["--preview"] else {}
    print(result if isinstance(result, str) else json.dumps(result))
