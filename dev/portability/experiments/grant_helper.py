"""Offline one-use grant replay. See grant_helper.md."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

from pending_pause import OLD, NEW, note_args, stage
from repo_revision import NAME, FACT, SEED

HERE = Path(__file__).resolve().parent


def trial(source, base, host, invisible, guarded):
    root, home, repo = base / "plugin", base / "home", base / "repo"
    stage(source, root)
    home.mkdir()
    repo.mkdir()
    helper = root / "hooks/si.sh"
    env = dict(PATH="/usr/bin:/bin", HOME=str(home), USERPROFILE=str(home),
               TMPDIR=str(base), GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null")

    def run(args, data=b""):
        subprocess.run(args, cwd=repo, env=env, input=data, capture_output=True,
                       timeout=10, check=True)

    layers = ["revision", "repo_revision", "review_file"]
    if guarded:
        layers.append("grant_helper")
    for layer in layers:
        run(["patch", "--batch", "-F0", helper], (HERE / (layer + ".patch")).read_bytes())
    run(["git", "init", "-q"])
    (repo / ".git/info/exclude").write_text("/" + NAME + "\n")
    note = repo / NAME
    note.write_bytes(SEED)
    log = home / ".claude/self-improve/log.md"
    log.parent.mkdir(parents=True)
    log.write_bytes(b"fixture\n")
    session = note_args(host, {"session_id": "shared", "cwd": str(repo)})[-1]
    fields = ("repo-v1", str(repo.resolve()), NAME, "replace", NEW, FACT, "")
    digest = sha256("\0".join(fields).encode()).hexdigest()
    with note.open("rb") as held:
        config = dict(host=host, session=session, invisible=invisible, fd=held.fileno(),
                      helper=str(helper), note=str(note), log=str(log), digest=digest,
                      old=OLD, line=NEW, guarded=guarded)
        subprocess.run([shutil.which("node"), HERE / "grant_helper.mjs"], cwd=repo,
                       env=env, input=json.dumps(config).encode(), pass_fds=(held.fileno(),),
                       check=True, timeout=20)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plugin", type=Path)
    source = parser.parse_args().plugin
    for host in ("codex", "copilot"):
        for invisible in (False, True):
            for guarded in (False, True):
                with tempfile.TemporaryDirectory(prefix="grant trial ") as folder:
                    trial(source, Path(folder), host, invisible, guarded)
