"""Linux personal note replay comparison. See personal_replay.md."""
import argparse
from hashlib import sha256
from pathlib import Path
import subprocess
import tempfile

from pending_pause import note_args
from qualified_roundtrip import HOSTS, INITIAL, CORRECTED, PINS, paths, pinned, require
from revision import PATCH

REFUSED = "Not changed: review the current file again."
OTHER = "Prefer numbered headings."
UPDATED = "Prefer short headings."


def trial(source, home, host, action, case, guarded):
    work = home / "empty"
    work.mkdir()
    env = dict(PATH="/usr/bin:/bin", HOME=str(home), USERPROFILE=str(home),
               TMPDIR=str(home), GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null")
    hooks = home / "plugin/hooks"
    hooks.mkdir(parents=True)
    for name, digest in PINS.items():
        (hooks / name).write_bytes(pinned(source / "hooks" / name, digest))
    helper = hooks / "si.sh"
    layers = [pinned(PATCH, "fd47e05f772098ce1a7a9b303f40e8921786492e")]
    if guarded:
        layers.append(Path(__file__).with_suffix(".patch").read_bytes())
    for patch in layers:
        subprocess.run(["patch", "--batch", "-F0", helper], input=patch, cwd=work,
                       env=env, check=True, capture_output=True, timeout=5)
    note, _, log = paths(home)
    alternate = note.with_name("working-style.md")
    identity = {"session_id": "shared", "cwd": str(work)}
    writer = note_args(host, identity)
    peer = note_args(next(h for h in HOSTS if h != host), identity)
    require(writer != peer, "session collision")

    def call(args, value, stream=None):
        fds = (stream.fileno(),) if guarded and stream else ()
        child = dict(env, REVIEW_FD=str(fds[0])) if fds else env
        return subprocess.run(["bash", helper, *args], input=value + "\n", text=True,
                              pass_fds=fds, env=child, cwd=work, capture_output=True,
                              timeout=10, check=True).stdout.strip()

    def save(args, value):
        require(call(args, value).startswith("Saved:"), "seed or recreation failed")

    def review(args, operation, target, stream):
        stream.seek(0)
        row, = [r for r in stream.read().splitlines() if r.startswith(b"- " + target.encode() + b" (")]
        return [*args, operation, target, "--expect-sha256", sha256(row).hexdigest()]

    def snapshot():
        return note.read_bytes(), log.read_bytes(), alternate.read_bytes()

    save(writer, OTHER)
    save(writer, INITIAL)
    save([peer[0], "working-style", *peer[2:]], OTHER)
    original = snapshot()
    value = CORRECTED if action == "--replace" else ""
    with note.open("rb") as held:
        stale = review(writer, action, INITIAL, held)
        if case == "recreated":
            with note.open("rb") as current:
                reply = call(review(peer, "--remove", INITIAL, current), "", current)
            require(reply.startswith("Removed:") and INITIAL not in note.read_text(), "peer delete")
            save(peer, INITIAL)
            require(note.read_bytes() == original[0], "recreation not byte-identical")
        elif case in ("same", "other"):
            path = note if case == "same" else alternate
            args = [peer[0], path.stem, *peer[2:]]
            with path.open("rb") as current:
                reply = call(review(args, "--replace", OTHER, current), UPDATED, current)
            require(reply.startswith("Saved:") and UPDATED in path.read_text(), "peer edit")
        before = snapshot()
        if case == "wrong":
            with alternate.open("rb") as wrong:
                reply = call(stale, value, wrong)
        else:
            reply = call(stale, value, None if case == "missing" else held)
        refused = reply == REFUSED
        require(refused == (guarded and case != "other"), "unexpected review decision")
        if refused:
            require(snapshot() == before, "refusal wrote data")
            with note.open("rb") as current:
                reply = call(review(writer, action, INITIAL, current), value, current)

    data, history, other = snapshot()
    row, = [r for r in before[0].splitlines(keepends=True) if INITIAL.encode() in r]
    new = row.replace(INITIAL.encode(), value.encode()) if value else b""
    require(data == before[0].replace(row, new) and other == before[2], "collateral change")
    require(history.startswith(before[1]), "history lost")
    entry, = history[len(before[1]):].decode().splitlines()
    detail = (f'replaced "{row.decode().strip()}" with "{new.decode().strip()}"'
              if value else f'removed "{row.decode().strip()}"')
    require(entry.endswith(detail) and reply.startswith("Saved:" if value else "Removed:"),
            "unexpected edit receipt")
    return int(not refused)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plugin", type=Path)
    source = parser.parse_args().plugin.resolve()
    for guarded in (False, True):
        cases = ["recreated", "same", "other"] + (["missing", "wrong"] if guarded else [])
        for case in cases:
            accepted = 0
            for host in HOSTS:
                for action in ("--replace", "--remove"):
                    with tempfile.TemporaryDirectory() as folder:
                        accepted += trial(source, Path(folder), host, action, case, guarded)
            print("held" if guarded else "row", case, accepted, "of 4 accepted", flush=True)
