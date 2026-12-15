"""Run pause_timeout.py DIR for 0.2.96 or pause_timeout.py DIR --check-warning for 0.2.97."""
import argparse
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile
import time

PINS = {"si.sh": "c62ea9dccae8e11a2b9a9e0952d876d86473f220",
        "secret-guard.sh": "71b5a45ab4f2fbd65b862b025656bd5f5447f180"}
WARNING_PINS = {**PINS, "si.sh": "7d5c4bac27bd47564b766abc7b359e2168b403b5"}
BARRIER = """#!/bin/bash
if [[ ${!#} == "$HOME/.claude/rules/conventions.md" ]]; then
    touch "$HOME/ready"
    for ((i=0; i<500; i++)); do
        [[ -e "$HOME/go" ]] && break
        sleep 0.02
    done
    [[ -e "$HOME/go" ]] || exit 70
fi
exec "$REAL_MV" "$@"
"""


def require(ok, label):
    if not ok:
        raise RuntimeError(label)


def trial(home, source, hold, check_warning=False):
    hooks = home / "plugin/hooks"
    hooks.mkdir(parents=True)
    pins = WARNING_PINS if check_warning else PINS
    for name, digest in pins.items():
        path = hooks / name
        shutil.copyfile(source / name, path)
        actual = subprocess.check_output(["git", "hash-object", path], text=True).strip()
        require(actual == digest, "unexpected fixture")
    env = dict(HOME=str(home), USERPROFILE=str(home), PATH=os.environ["PATH"])
    state = home / ".claude/self-improve"
    note = home / ".claude/rules/conventions.md"
    log = state / "log.md"
    marker = state / "paused/sample"
    lock = state / "note.lock"
    line = b"charts use violet labels."
    base = ["bash", str(hooks / "si.sh")]
    save = base + ["note", "conventions", "--session", "sample"]

    def pause():
        start = time.monotonic()
        reply = subprocess.run(base + ["pause", "sample"], cwd=home, env=env,
                               capture_output=True, check=True, timeout=6)
        require(b"Saving paused" in reply.stdout and marker.read_bytes().startswith(b"paused"),
                "no confirmed pause")
        if check_warning:
            require(len(reply.stdout.splitlines()) == 1, "expected one pause line")
            require((b"may still be finished" in reply.stdout) == hold,
                    "missing or spurious timeout warning")
        return round(time.monotonic() - start, 3)

    writer_env = env.copy()
    if hold:
        wrapper = home / "mv"
        wrapper.write_text(BARRIER)
        wrapper.chmod(0o700)
        writer_env.update(PATH=str(home) + os.pathsep + env["PATH"], REAL_MV=shutil.which("mv"))
    with subprocess.Popen(save, cwd=home, env=writer_env, stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as writer:
        try:
            writer.stdin.write(line + b"\n")
            writer.stdin.close()
            if hold:
                limit = time.monotonic() + 4
                while not (home / "ready").exists():
                    require(writer.poll() is None and time.monotonic() < limit, "barrier missed")
                    time.sleep(0.01)
                require(lock.is_dir() and not note.exists(), "wrong barrier")
                delay = pause()
                require(lock.is_dir() and not note.exists() and writer.poll() is None,
                        "writer moved before acknowledgment")
                print("log already contains line at acknowledgment:", line in log.read_bytes())
                (home / "go").touch()
            require(writer.wait(timeout=6) == 0 and b"Saved:" in writer.stdout.read(), "save")
        finally:
            (home / "go").touch()
            if writer.poll() is None:
                writer.kill()
    before = (note.read_bytes(), log.read_bytes())
    require(all(line in data for data in before), "incomplete save")
    if not hold:
        delay = pause()
    after = subprocess.run(save, input=b"charts use red labels.\n", cwd=home, env=env,
                           capture_output=True, check=True, timeout=6)
    require(b"saving is paused" in after.stdout and before == (note.read_bytes(), log.read_bytes()),
            "follow-up changed store")
    require(not lock.exists(), "lock remained")
    if check_warning:
        other = b"charts use green labels."
        allowed = subprocess.run(save[:-1] + ["other"], input=other + b"\n", cwd=home,
                                 env=env, capture_output=True, check=True, timeout=6)
        updated = (note.read_bytes(), log.read_bytes())
        require(b"Saved:" in allowed.stdout and
                all(line in data and other in data for data in updated),
                "other session could not save independently")
        retry = subprocess.run(save, input=b"charts use red labels.\n", cwd=home, env=env,
                               capture_output=True, check=True, timeout=6)
        require(b"saving is paused" in retry.stdout and
                updated == (note.read_bytes(), log.read_bytes()) and not lock.exists(),
                "other session disturbed the pause")
    return delay


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--check-warning", action="store_true")
    args = parser.parse_args()
    late = 0
    for held in (False, True, True):
        with tempfile.TemporaryDirectory() as tmp:
            duration = trial(Path(tmp), args.source.resolve(), held, args.check_warning)
            print("late save" if held else "control", "pause seconds", duration)
            late += int(held)
    if late and not args.check_warning:
        sys.exit("Declared timeout limit reproduced in both held cases")
    print("Timeout warnings and session isolation passed")
