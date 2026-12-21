"""Use aa76254 in a disposable home. No model or editor."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from reader_coverage import PINS, pinned
from P2b_transport import paths, require
from whole_lines import HEADER, LABEL, LIMIT, render, startup


def run(home, source):
    env = dict(HOME=str(home), USERPROFILE=str(home), TMPDIR=str(home),
               PATH="/usr/bin:/bin", GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null")
    for name, digest in PINS.items():
        (home / name).write_bytes(pinned(source / "hooks" / name, digest))
    work = home / "empty"
    work.mkdir()
    for text, flags in [("Use café labels unless printing a receipt.", []),
                        ("The fixture clock stops on holidays.", ["--found", "inspect clock.md"])]:
        reply = subprocess.run(["bash", home / "si.sh", "note", "conventions",
                                "--session", "fixture", *flags], cwd=work, env=env,
                               input=text + "\n", capture_output=True, text=True,
                               check=True, timeout=10)
        require(reply.stdout.startswith("Saved:"), "seed")
    note, repo, log = paths(home)
    user, found = note.read_text().splitlines()[2:]
    repo.write_text(user)
    before = [p.read_bytes() for p in (note, repo, log)]
    settings = home / "settings.md"

    def check(rows, users, observations, notice="", repository=""):
        personal = "\r\n".join([*HEADER, *rows])
        for host, event in (("codex", "SessionStart"), ("copilot", "sessionStart")):
            settings.write_text(f"deliver_{host}: no\n")
            require(startup(host, event, settings, lambda: 1 / 0) == ({}, ""), "consent")
            settings.write_text(f"deliver_{host}: yes\n")
            out, local = startup(host, event, settings, lambda: (personal, repository))
            require(local == notice, "wrong local notice")
            if host == "codex" and notice:
                require(out.pop("systemMessage") == notice, "missing event warning")
            if users or observations or repository:
                fields = out["hookSpecificOutput"] if host == "codex" else out
                context = fields["additionalContext"]
                require(context.startswith(LABEL) and len(context.encode()) <= LIMIT, "frame")
                require(json.loads(context[len(LABEL):]) == dict(
                    user=users, observations=observations, repository=repository), "payload")
            else:
                require(not out, "unexpected context")

    check([user, found], [user], [found], repository=repo.read_text())
    check([found], [], [found])
    check([], [], [], "No personal lines loaded.", user)
    check([user, found[:-1]], [user], [], "Skipped Conventions lines: 4.")
    check([user.replace("café", "caf\u202ee"), found], [], [found], "Skipped Conventions lines: 3.")
    none = "Skipped Conventions lines: 3. No personal lines loaded."
    check([found.replace("`", "")], [], [], none)
    check([found + user[1:]], [], [], none)
    check([found.replace("clock", "cl\u0000ock")], [], [], none)
    check(["# Sample", user], [], [], "Skipped Conventions lines: 3, 4. No personal lines loaded.")
    check(["bad"] * 7, [], [], "Skipped Conventions lines: 3, 4, 5, 6, 7 and 2 more. No personal lines loaded.")
    base = render("\n".join([*HEADER, user]), "")[0]
    exact = user.replace("café", "café" + "x" * (LIMIT - len(base.encode())))
    check([exact], [exact], [])
    check([exact.replace("café", "caféx"), found], [], [found], "Skipped Conventions lines: 3.")
    require(render(user, "") == ("", "Invalid Conventions header. No context loaded."), "header")
    require(render("\n".join([*HEADER, user]), "x" * LIMIT) ==
            (base, "Repository text skipped."), "repository budget")
    require(startup("copilot", "userPromptSubmitted", settings, lambda: 1 / 0) == ({}, ""), "prompt")
    require(before == [p.read_bytes() for p in (note, repo, log)], "mutation")
    print("12 paired command cases plus header, repository budget and prompt controls passed")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        run(Path(folder), Path(sys.argv[1]).resolve())
