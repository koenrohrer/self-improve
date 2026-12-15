"""Run with python3 pause_timeout.py DIR containing the two pinned scripts."""
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile
import time

PINS = {"si.sh": "c62ea9dccae8e11a2b9a9e0952d876d86473f220",
        "secret-guard.sh": "71b5a45ab4f2fbd65b862b025656bd5f5447f180"}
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


def trial(home, source, hold):
    hooks = home / "plugin/hooks"
    hooks.mkdir(parents=True)
    for name, digest in PINS.items():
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
    return delay


if __name__ == "__main__":
    late = 0
    for held in (False, True, True):
        with tempfile.TemporaryDirectory() as tmp:
            duration = trial(Path(tmp), Path(sys.argv[1]).resolve(), held)
            print("late save" if held else "control", "pause seconds", duration)
            late += int(held)
    if late:
        sys.exit("Acknowledgment regression reproduced in both held cases")
