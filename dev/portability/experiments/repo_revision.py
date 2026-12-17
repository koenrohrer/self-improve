"""Disposable Git replay trial. See repo_revision.md."""
import argparse
from hashlib import sha256
from pathlib import Path
import subprocess
import tempfile

from pending_pause import OLD, NEW, PEER, check, complete, note_args, pending, stage
from revision import PATCH

NAME = "CLAUDE.local.md"
FACT = f"- {OLD} (2026-12, told by user)"
SEED = f"{FACT}\n- {PEER} (2026-12, told by user)\n".encode()


def trial(source, base, host, action, scoped):
    root, home = base / "plugin", base / "home"
    stage(source, root)
    home.mkdir()
    helper = root / "hooks/si.sh"
    env = dict(PATH="/usr/bin:/bin", HOME=str(home), USERPROFILE=str(home),
               TMPDIR=str(base), GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null")

    def run(cwd, args, data=b""):
        return subprocess.run(args, cwd=cwd, env=env, input=data, capture_output=True,
                              timeout=10, check=True).stdout

    run(home, ["patch", "--batch", "-F0", helper], PATCH.read_bytes())
    if scoped:
        run(home, ["patch", "--batch", "-F0", helper],
            Path(__file__).with_suffix(".patch").read_bytes())
    a, b = (base / label / "same name" for label in ("left", "right"))
    exclude = Path(".git/info/exclude")
    log = home / ".claude/self-improve/log.md"
    log.parent.mkdir(parents=True)
    log.write_bytes(b"fixture\n")
    for repo in (a, b):
        repo.mkdir(parents=True)
        run(repo, ["git", "init", "-q"])
        (repo / exclude).write_text("/" + NAME + "\n")
        (repo / NAME).write_bytes(SEED)

    def snapshot():
        return [p.read_bytes() for p in (a / NAME, b / NAME, log, a / exclude, b / exclude)]

    body = NEW if action == "replace" else ""
    fields = ("repo-v1", str(a.resolve()), NAME, action, body, FACT, "")
    digest = sha256(("\0".join(fields) if scoped else FACT).encode()).hexdigest()
    args = note_args(host, {"session_id": "shared", "cwd": str(a)})
    args[1] = "repo"
    prefix = ["bash", helper, *args, "--expect-sha256", digest]
    operation = ["--" + action, OLD]

    def invoke(repo, op=operation, line=body):
        return run(repo, prefix + op, (line + "\n").encode()).decode()

    def refused(before, reply):
        check(reply.startswith("Not changed:") and snapshot() == before, "unsafe edit")

    def changed(repo, reply, before):
        result = snapshot()
        target = int(repo == b)
        check(reply.startswith("Saved:" if body else "Removed:") and
              OLD.encode() not in result[target] and PEER.encode() in result[target] and
              (NEW.encode() in result[target]) == bool(body) and
              result[1-target] == before[1-target] and result[3:] == before[3:] and
              result[2].startswith(before[2]) and OLD.encode() in result[2][len(before[2]):],
              "unexpected edit or history")

    before = snapshot()
    reply = invoke(b)
    if not scoped:
        changed(b, reply, before)
        return
    refused(before, reply)
    refused(before, invoke(a, operation + ["--dir", str(b)]))
    refused(before, invoke(a, ["--remove" if body else "--replace", OLD],
                           "" if body else NEW))
    if body:
        refused(before, invoke(a, line="Use orange chart labels."))
    note = a / NAME
    note.write_bytes(SEED.replace(OLD.encode(), (OLD + " Only in drafts.").encode()))
    refused(snapshot(), invoke(a))
    note.write_bytes(SEED)
    for link in ("symlink_to", "hardlink_to"):
        note.unlink()
        getattr(note, link)(b / NAME)
        refused(before, invoke(a))
        check(note.samefile(b / NAME), "link replaced")
        note.unlink()
        note.write_bytes(SEED)
    (a / exclude).write_bytes(b"")
    refused(snapshot(), invoke(a))
    (a / exclude).write_bytes(before[3])
    track = ["git", "add", "-f", "--", NAME]
    if body:
        with pending(prefix[1:] + operation, dict(cwd=a, env=env, text=True),
                     base / "trace") as proc:
            run(a, track)
            refused(before, complete(proc, body))
    else:
        run(a, track)
        refused(before, invoke(a))
    run(a, ["git", "rm", "--cached", "-q", "--", NAME])
    sid = args[-1]
    check(b"Saving paused" in run(a, ["bash", helper, "pause", sid]), "pause")
    check("saving is paused" in invoke(a) and snapshot() == before, "paused edit")
    check(b"Saving resumed" in run(a, ["bash", helper, "resume", sid]), "resume")
    changed(a, invoke(a), before)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plugin", type=Path)
    source = parser.parse_args().plugin
    for host in ("codex", "copilot"):
        for action in ("replace", "remove"):
            for scoped in (False, True):
                with tempfile.TemporaryDirectory(prefix="repo trial ") as folder:
                    trial(source, Path(folder), host, action, scoped)
                print(host, action, "scope checks passed" if scoped else "replay reproduced")
