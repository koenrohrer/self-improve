"""Run stale_correction.py DIR on the pinned 0.2.102 plugin directory.

Characterization only. Exit 1 if any stale replacement wins, 2 on error.
"""
from pathlib import Path
import argparse
import subprocess
import tempfile
import sys

from pending_pause import OLD, NEW, check, complete, note_args, pending, stage


def trial(source, base, host, revision):
    root, home = base / "plugin", base / "home"
    stage(source, root)
    home.mkdir()
    helper = str(root / "hooks/si.sh")
    env = dict(PATH="/usr/bin:/bin", HOME=str(home), USERPROFILE=str(home),
               TMPDIR=str(base), GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null")
    options = dict(cwd=home, env=env, text=True)
    rules = home / ".claude/rules/conventions.md"
    log = home / ".claude/self-improve/log.md"

    def command(label):
        return [helper, *note_args(label, {"session_id": "shared", "cwd": str(home)})]

    def save(cmd, line):
        result = subprocess.run(["bash", *cmd], **options, input=line + "\n",
                                check=True, capture_output=True, timeout=10)
        check("Saved:" in result.stdout, "control save failed")

    writer = command(host)
    peer = command("copilot" if host == "codex" else "codex")
    save(writer, OLD)
    replace = ["--replace", OLD]
    with pending(writer + replace, options, base / "trace") as proc:
        save(peer + replace, revision)
        before = rules.read_bytes(), log.read_bytes()
        check(all(revision.encode() in data for data in before), "peer change missing")
        reply = complete(proc, NEW)
    after = rules.read_bytes(), log.read_bytes()
    if "Not changed:" in reply and "Saved:" not in reply and after == before:
        return False
    check("Saved:" in reply and revision.encode() not in after[0] and
          after[1].startswith(before[1]) and NEW.encode() in after[0] and
          NEW.encode() in after[1][len(before[1]):], "unexpected or partial result")
    return True


def main(source):
    lost = 0
    for host in ("codex", "copilot"):
        for case, revision in [("disjoint", "Use red chart labels."),
                               ("extended", OLD + " Only in drafts."),
                               ("case-folded", OLD.upper() + " Only in drafts.")]:
            with tempfile.TemporaryDirectory(prefix="stale correction ") as folder:
                overwritten = trial(source, Path(folder), host, revision)
            print(host, case, "overwritten" if overwritten else "preserved")
            lost += overwritten
    return int(lost > 0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plugin", type=Path)
    try:
        status = main(parser.parse_args().plugin)
    except Exception as exc:
        print("inconclusive", type(exc).__name__, file=sys.stderr)
        raise SystemExit(2) from exc
    raise SystemExit(status)
