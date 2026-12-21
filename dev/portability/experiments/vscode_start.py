"""Copilot editor callback, limited to the isolated paired command."""
import json
import os
from pathlib import Path
import sys

from paired_start import identity, read, unique_fields


def callback(name):
    home = Path.home()
    cwd = Path.cwd()
    lab = Path(os.environ["SI_PAIR"])
    if (home.name != "home" or home.parent.parent != Path("/private/tmp")
            or not home.parent.name.startswith("si.") or not (lab / "offline-fixture").is_file()
            or os.getenv("COPILOT_PROJECT_DIR") != str(cwd) or lab not in cwd.parents):
        return {}
    event = json.load(sys.stdin, object_pairs_hook=unique_fields)
    out = {}
    if name == "start":
        sid = "vscode-" + identity("copilot", event, cwd)
        try:
            out = read(lab, "copilot", sid, cwd, adapter="vscode-copilot")
        except (OSError, ValueError):
            pass
    elif (name != "prompt" or event["cwd"] != str(cwd) or event["prompt"] not in ("FixtureMaple00.", "FixtureMaple01.")
          or set(event) != {"sessionId", "prompt", "timestamp", "cwd"}):
        return {}
    with (lab / "vscode-copilot/events").open("a") as log:
        print(json.dumps([name, event["sessionId"], str(cwd), len(out.get("additionalContext", "").encode())]),
              file=log)
    return out


if __name__ == "__main__":
    try:
        reply = callback(sys.argv[1])
    except (OSError, KeyError, ValueError, RecursionError):
        reply = {}
    print(json.dumps(reply))
