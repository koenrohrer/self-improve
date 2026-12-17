"""Forced contention in disposable profiles. See qualified_lock.md."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from pending_pause import note_args
from qualified_roundtrip import HOSTS, INITIAL, NEW, OLD, PINS, paths, pinned, require, sentence
from revision import PATCH, REFUSAL

STARTUP = Path(__file__).with_name("qualified_roundtrip.py").resolve()
PLAIN = sentence(OLD)
CHANGE = sentence(NEW)


def wait_for(condition, task):
    deadline = time.monotonic() + 4
    while not condition():
        require(not task.done() and time.monotonic() < deadline, "missing contention")
        time.sleep(.01)


def trial(source, home, first, action):
    work = home / "empty"
    work.mkdir()
    env = dict(PATH="/usr/bin:/bin", HOME=str(home), USERPROFILE=str(home),
               TMPDIR=str(home), GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null")
    for name, digest in PINS.items():
        (home / name).write_bytes(pinned(source / "hooks" / name, digest))
    helper = home / "si.sh"
    subprocess.run(["patch", "--batch", "-F0", helper], cwd=work, env=env,
                   input=pinned(PATCH, "fd47e05f772098ce1a7a9b303f40e8921786492e"),
                   check=True, capture_output=True, timeout=5)
    note, _, log = paths(home)
    lock = log.parent / "note.lock"
    second, = [host for host in HOSTS if host != first]
    args = {h: note_args(h, {"session_id": "shared", "cwd": str(work)}) for h in HOSTS}
    require(args[first] != args[second], "session collision")

    def write(host, value, flags=(), gate=False, trace=None):
        child = dict(env, PATH=f"{home}:/usr/bin:/bin") if gate else env
        cmd = ["bash", *(["-x"] if trace else []), helper, *args[host], *flags]
        return subprocess.run(cmd, cwd=work, env=child, input=value + "\n", text=True,
                              stdout=subprocess.PIPE, stderr=trace or subprocess.PIPE,
                              check=True, timeout=12).stdout.strip()

    def review(target, flag="--replace"):
        row, = note.read_bytes().splitlines()[2:]
        require(row.startswith(b"- " + target.encode() + b" ("), "unexpected reviewed value")
        return [flag, target, "--expect-sha256", sha256(row).hexdigest()]

    def snapshot():
        return note.read_bytes(), log.read_bytes()

    def verify(before, old, new):
        prior, history = before
        current, updated = snapshot()
        require(not lock.exists() and current == prior.replace(old.encode(), new.encode(), 1)
                and updated.startswith(history), "wrong store or leaked lock")
        entry, = updated[len(history):].decode().splitlines()
        require(entry.endswith(f'replaced "{prior.decode().splitlines()[2]}" with '
                               f'"{current.decode().splitlines()[2]}"'), "wrong log")
        for host, event in HOSTS.items():
            (home / "settings.md").write_text(f"deliver_{host}: yes\n")
            out = subprocess.check_output([sys.executable, "-B", STARTUP, "--startup", host],
                                          cwd=work, env=env, timeout=10)
            expected = {}
            if new == INITIAL:
                expected = {"additionalContext": json.dumps({"personal told": INITIAL})}
                if host == "codex":
                    expected = {"hookSpecificOutput": {"hookEventName": event, **expected}}
            require(json.loads(out) == expected and snapshot() == (current, updated),
                    "wrong fresh context or read side effect")

    require(write(first, PLAIN).startswith("Saved:"), "seed")
    before = snapshot()
    leading, queued = review(PLAIN), review(PLAIN, action)
    # Only the leading writer sees this shim. Its stdin remains the real row.
    shim = home / "sha256sum"
    shim.write_text("""#!/bin/bash
set -eu
test -d "$HOME/.claude/self-improve/note.lock"
touch "$HOME/held"
for ((i=0; i<500; i++)); do
    if test -f "$HOME/go"; then exec /usr/bin/sha256sum; fi
    sleep .01
done
exit 1
""")
    shim.chmod(0o700)
    trace = home / "waiting.trace"
    with ThreadPoolExecutor(2) as pool, trace.open("w") as stream:
        leader = pool.submit(write, first, INITIAL, leading, True)
        try:
            wait_for((home / "held").exists, leader)
            waiter = pool.submit(write, second, CHANGE if action == "--replace" else "",
                                 queued, False, stream)
            wait_for(lambda: "+ sleep 0.1" in trace.read_text().partition("+ note_lock\n")[2],
                     waiter)
            require(lock.is_dir() and snapshot() == before, "premature write")
        finally:
            (home / "go").touch()
        require(leader.result().startswith("Saved:") and waiter.result() == REFUSAL,
                "stale operation not refused")
    verify(before, PLAIN, INITIAL)
    for old, new in ((INITIAL, PLAIN), (PLAIN, INITIAL)):
        before = snapshot()
        require(write(second, new, review(old)).startswith("Saved:"), "reviewed edit blocked")
        verify(before, old, new)
    print(first, "before", second, action, "verified")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plugin", type=Path)
    source = parser.parse_args().plugin.resolve()
    for host in HOSTS:
        for flag in ("--replace", "--remove"):
            with tempfile.TemporaryDirectory() as folder:
                trial(source, Path(folder), host, flag)
