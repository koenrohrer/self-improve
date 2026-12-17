"""Offline correction and undo controls. See revision.md for the decision rule."""
import argparse
from hashlib import sha256
from pathlib import Path
import subprocess
import tempfile

from pending_pause import OLD, NEW, PEER, check, complete, note_args, pending, stage

PATCH = Path(__file__).with_suffix(".patch")
REFUSAL = "Not changed: review the current note again."
CASES = ("different", "extended", "uppercase", "case-only", "missing", "wrong",
         "pause", "unrelated", "undo-replace", "undo-remove", "ambiguous", "source-only")


def trial(source, base, host, case):
    root, home = base / "plugin", base / "home"
    stage(source, root)
    home.mkdir()
    env = dict(PATH="/usr/bin:/bin", HOME=str(home), USERPROFILE=str(home),
               TMPDIR=str(base), GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null")
    helper = root / "hooks/si.sh"
    subprocess.run(["patch", "--batch", "-F0", str(helper)], input=PATCH.read_bytes(),
                   cwd=home, env=env, check=True, capture_output=True, timeout=5)
    options = dict(cwd=home, env=env, text=True)
    rules = home / ".claude/rules/conventions.md"
    log = home / ".claude/self-improve/log.md"

    def cmd(label):
        return note_args(label, {"session_id": "shared", "cwd": str(home)})

    writer = cmd(host)
    peer = cmd("copilot" if host == "codex" else "codex")

    def run(args, line=""):
        return subprocess.run(["bash", str(helper), *args], **options, input=line + "\n",
                              check=True, capture_output=True, timeout=10).stdout.strip()

    def snapshot():
        return rules.read_bytes(), log.read_bytes()

    def reviewed(text):
        fact, = [row for row in rules.read_bytes().splitlines() if text.encode() in row]
        return ["--expect-sha256", sha256(fact).hexdigest()]

    def save(args, line):
        check("Saved:" in run(args, line), "control save failed")
        check(all(line.encode() in data for data in snapshot()), "partial save")

    def refuse(args, line):
        before = snapshot()
        check(run(args, line) == REFUSAL and before == snapshot(), "unsafe undo")

    save(writer, OLD)
    save(peer, PEER)
    evidence = reviewed(OLD)
    revision = OLD + " Only in drafts."
    if case.startswith("undo"):
        if case == "undo-replace":
            save(writer + ["--replace", OLD] + evidence, NEW)
            target, action, line = NEW, "--replace", OLD
        else:
            target, action, line = OLD, "--remove", ""
        stale = writer + [action, target] + reviewed(target)
        changed = target + " Only in drafts."
        save(peer + ["--replace", target] + reviewed(target), changed)
        refuse(stale, line)
        before = log.read_bytes()
        reply = run(writer + [action, changed] + reviewed(changed), line)
        notes, history = snapshot()
        check(history.startswith(before) and changed.encode() in history[len(before):]
              and PEER.encode() in notes and changed.encode() not in notes, "partial undo")
        if line:
            check("Saved:" in reply and OLD.encode() in notes and NEW.encode() not in notes,
                  "restore failed")
        else:
            check("Removed:" in reply and OLD.encode() not in notes, "removal failed")
        return

    if case == "missing":
        evidence = []
    elif case == "wrong":
        evidence = reviewed(PEER)
    args = [str(helper), *writer, "--replace", OLD, *evidence]
    with pending(args, options, base / "trace") as proc:
        if case == "pause":
            check("Saving paused for this session." in run(["pause", writer[-1]]), "pause")
        elif case == "unrelated":
            revision = "Include numbered headings."
            save(peer + ["--replace", PEER] + reviewed(PEER), revision)
        elif case == "source-only":
            save(peer + ["--replace", OLD, "--found", "fixture"] + reviewed(OLD), OLD)
            check(reviewed(OLD) != evidence and b"found by Claude" in rules.read_bytes(),
                  "source did not change")
        elif case == "ambiguous":
            save(peer, revision)
        elif case not in ("wrong", "missing"):
            revision = {"different": "Use red chart labels.", "uppercase": revision.upper(),
                        "case-only": OLD.upper()}.get(case, revision)
            save(peer + ["--replace", OLD] + reviewed(OLD), revision)
        before = snapshot()
        reply = complete(proc, NEW).strip()
    if case == "unrelated":
        notes, history = snapshot()
        check("Saved:" in reply and OLD.encode() not in notes and revision.encode() in notes
              and NEW.encode() in notes and history.startswith(before[1])
              and NEW.encode() in history[len(before[1]):], "unrelated edit lost or blocked")
    else:
        check(snapshot() == before, "unexpected mutation")
        if case == "pause":
            check("saving is paused" in reply and "Saved:" not in reply, "pause lost")
        else:
            check(reply == REFUSAL, "missing refusal")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plugin", type=Path)
    source = parser.parse_args().plugin
    for host in ("codex", "copilot"):
        for case in CASES:
            with tempfile.TemporaryDirectory(prefix="revision test ") as folder:
                trial(source, Path(folder), host, case)
            print(host, case, "passed")
