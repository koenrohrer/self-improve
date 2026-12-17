"""Linked worktrees and identical file recreation. See review_file.md."""
import argparse
from hashlib import sha256
from pathlib import Path
import subprocess
import tempfile

from pending_pause import OLD, NEW, PEER, check, complete, note_args, pending, stage
from repo_revision import NAME, FACT, SEED

HERE = Path(__file__).resolve().parent
REFUSED = "Not changed: review the current file again."


def trial(source, base, host, action, guarded):
    root, home = base / "plugin", base / "home"
    stage(source, root)
    home.mkdir()
    helper = root / "hooks/si.sh"
    env = dict(PATH="/usr/bin:/bin", HOME=str(home), USERPROFILE=str(home),
               TMPDIR=str(base), GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null")

    def run(cwd, args, data=b""):
        return subprocess.run(args, cwd=cwd, env=env, input=data, capture_output=True,
                              timeout=10, check=True).stdout

    layers = ["revision", "repo_revision"]
    if guarded:
        layers.append("review_file")
    for layer in layers:
        run(home, ["patch", "--batch", "-F0", helper], (HERE / (layer + ".patch")).read_bytes())
    a, b = base / "main checkout", base / "linked checkout"
    a.mkdir()
    run(a, ["git", "init", "-q"])
    run(a, ["git", "worktree", "add", "--orphan", "-b", "fixture", b])
    check((b / ".git").is_file(), "not linked")
    exclude = a / ".git/info/exclude"
    exclude.write_text("/" + NAME + "\n")
    log = home / ".claude/self-improve/log.md"
    log.parent.mkdir(parents=True)
    log.write_bytes(b"fixture\n")
    for repo in (a, b):
        (repo / NAME).write_bytes(SEED)
        run(repo, ["git", "check-ignore", "-q", NAME])

    def snapshot():
        return tuple(p.read_bytes() for p in (a / NAME, b / NAME, log, exclude))

    body = NEW if action == "replace" else ""

    def review(repo, stream):
        check(stream.readline().rstrip(b"\n") == FACT.encode(), "wrong reviewed line")
        fields = ("repo-v1", str(repo.resolve()), NAME, action, body, FACT, "")
        digest = sha256("\0".join(fields).encode()).hexdigest()
        args = note_args(host, {"session_id": "shared", "cwd": str(repo)})
        args[1] = "repo"
        return [str(helper), *args, "--expect-sha256", digest, "--" + action, OLD]

    def options(repo, stream):
        fd = stream.fileno()
        return dict(cwd=repo, env=dict(env, REVIEW_FD=str(fd)), text=True, pass_fds=(fd,))

    def invoke(cmd, repo, stream):
        opts = options(repo, stream) if stream else dict(cwd=repo, env=env, text=True)
        return subprocess.run(["bash", *cmd], **opts, input=body + "\n", capture_output=True,
                              timeout=10, check=True).stdout.strip()

    def refused(before, reply, expected=REFUSED):
        check(reply == expected and snapshot() == before, "refusal failed")

    def changed(before, reply, index):
        after = snapshot()
        check(reply.startswith("Saved:" if body else "Removed:") and
              OLD.encode() not in after[index] and PEER.encode() in after[index] and
              (NEW.encode() in after[index]) == bool(body) and
              after[1-index] == before[1-index] and after[3] == before[3] and
              after[2].startswith(before[2]) and OLD.encode() in after[2][len(before[2]):],
              "partial or unexpected edit")

    note = a / NAME
    with note.open("rb") as original, (b / NAME).open("rb") as other:
        cmd = review(a, original)
        before = snapshot()
        if guarded:
            refused(before, invoke(cmd, a, None))
            refused(before, invoke(cmd, a, other))
            # A valid handle for B must not make A's digest valid in B.
            refused(before, invoke(cmd, b, other), "Not changed: review the current note again.")
        if body:
            with pending(cmd, options(a, original), base / "trace") as proc:
                note.unlink()
                note.write_bytes(SEED)
                reply = complete(proc, body).strip()
        else:
            note.unlink()
            note.write_bytes(SEED)
            reply = invoke(cmd, a, original)
        if not guarded:
            changed(before, reply, 0)
            return
        refused(before, reply)

    # An atomic rewrite of a different line also replaces the file.
    with note.open("rb") as current:
        cmd = review(a, current)
        replacement = base / "replacement"
        replacement.write_bytes(SEED + b"- Additional fixture (2026-12, told by user)\n")
        replacement.replace(note)
        refused(snapshot(), invoke(cmd, a, current))

    for index, repo in enumerate((a, b)):
        with (repo / NAME).open("rb") as fresh:
            cmd = review(repo, fresh)
            sid = cmd[cmd.index("--session") + 1]
            check(b"Saving paused" in run(repo, ["bash", helper, "pause", sid]), "pause")
            before = snapshot()
            check("saving is paused" in invoke(cmd, repo, fresh) and snapshot() == before,
                  "paused edit")
            check(b"Saving resumed" in run(repo, ["bash", helper, "resume", sid]), "resume")
        # Discard the paused request. Review again after resuming.
        with (repo / NAME).open("rb") as fresh:
            cmd = review(repo, fresh)
            with (repo / NAME).open("ab") as append:
                append.write(b"- In-place addition (2026-12, told by user)\n")
            changed(snapshot(), invoke(cmd, repo, fresh), index)
            check(b"In-place addition" in (repo / NAME).read_bytes(), "in-place edit lost")
    check(b"Additional fixture" in note.read_bytes(), "unrelated edit lost")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plugin", type=Path)
    source = parser.parse_args().plugin
    for host in ("codex", "copilot"):
        for action in ("replace", "remove"):
            for guarded in (False, True):
                with tempfile.TemporaryDirectory(prefix="review lifetime ") as folder:
                    trial(source, Path(folder), host, action, guarded)
                print(host, action, "handle checks passed" if guarded else "replay reproduced")
