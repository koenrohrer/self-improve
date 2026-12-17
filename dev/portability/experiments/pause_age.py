"""Characterize pinned 0.2.102 startup cleanup. No adapter or model."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time

from copilot_release import stage, check


def trial(source, home, established, case):
    root = home / "plugin"
    stage(source, root)
    env = dict(PATH="/usr/bin:/bin", HOME=str(home), USERPROFILE=str(home),
               GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1", TMPDIR=str(home))

    def helper(*args, line=""):
        return subprocess.run(["bash", root / "hooks/si.sh", *args], cwd=home, env=env,
                              input=line, text=True, capture_output=True, check=True,
                              timeout=10).stdout

    state = home / ".claude/self-improve"
    marker = state / "paused/synthetic"
    rules = home / ".claude/rules/conventions.md"
    log = state / "log.md"

    def snapshot():
        return tuple(p.read_bytes() if p.exists() else None for p in (rules, log))

    if established:
        check(helper("note", "conventions", "--session", "seed",
                     line="Use orange labels.\n").startswith("Saved:"), "seed")
    if case != "missing":
        check(helper("pause", "synthetic").startswith("Saving paused"), "pause")
        if case in ("empty", "invalid"):
            marker.write_bytes(b"" if case == "empty" else b"invalid\n")
        if case.startswith("aged"):
            old = time.time() - 10 * 86400
            os.utime(marker, (old, old))
    original = marker.read_bytes() if marker.exists() else None
    if case != "aged-no-start":
        helper("session-start", line=json.dumps(dict(session_id="synthetic",
                                                     cwd=str(home), source="startup")))
    remaining = marker.read_bytes() if marker.exists() else None
    check(remaining == (None if case == "aged" else original), "cleanup changed")
    before = snapshot()
    line = "Use blue labels."
    reply = helper("note", "conventions", "--session", "synthetic", line=line + "\n")
    paused = case in ("recent", "aged-no-start")
    expected = "Not saved: saving is paused" if paused else "Saved:" if established else "Proposed:"
    check(reply.startswith(expected), "unexpected reply")
    if expected == "Saved:":
        check(all(data and line.encode() in data for data in snapshot()), "partial save")
    else:
        check(snapshot() == before, "unexpected change")
    print("seeded" if established else "empty", case, expected)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plugin", type=Path)
    source = parser.parse_args().plugin
    for established in (False, True):
        for case in ("recent", "missing", "empty", "invalid", "aged", "aged-no-start"):
            with tempfile.TemporaryDirectory() as folder:
                trial(source, Path(folder), established, case)
