"""Synthetic, qualified-only startup probe. See qualified_roundtrip.md."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from P2b_transport import HEADER, NEW, OLD, paths, require, sentence, session_output
from reader_coverage import PINS, pinned

EXCEPTION = " Except in drafts."
INITIAL = sentence(OLD) + EXCEPTION
CORRECTED = sentence(NEW) + EXCEPTION
HOSTS = {"codex": "SessionStart", "copilot": "sessionStart"}
PAIR = re.compile(r"- (End reports with [a-z]{4,24}\. Except in drafts\.) "
                  r"\([0-9]{4}-(?:0[1-9]|1[0-2]), told by user\)")


def qualified(home):
    """Accept a single complete pair. No fallback to the plain reader."""
    note, _, _ = paths(home)
    try:
        if note.is_symlink() or not note.is_file() or note.stat().st_size > 8192:
            return ""
        lines = note.read_bytes().decode().replace("\r\n", "\n").removesuffix("\n").split("\n")
    except (OSError, UnicodeError):
        return ""
    if len(lines) != 3 or lines[:2] != HEADER:
        return ""
    match = PAIR.fullmatch(lines[2])
    return json.dumps({"personal told": match[1]}) if match else ""


def trial(home, source, stale):
    work = home / "empty"
    work.mkdir()
    for name, digest in PINS.items():
        (home / name).write_bytes(pinned(source / "hooks" / name, digest))
    env = dict(HOME=str(home), USERPROFILE=str(home), TMPDIR=str(home),
               PATH="/usr/bin:/bin", GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null")
    note, repo, log = paths(home)
    settings = home / "settings.md"

    def run(*args, data=""):
        return subprocess.run(args, input=data, cwd=work, env=env, text=True,
                              capture_output=True, check=True, timeout=10).stdout

    def save(sid, value, *flags):
        reply = run("bash", home / "si.sh", "note", "conventions", "--session",
                    sid, *flags, data=value + "\n")
        require(reply.startswith("Saved:") and note.read_text().splitlines()[2].startswith(
            "- " + value + " ("), "save mismatch")
        return reply

    def snapshot():
        return tuple(p.read_bytes() for p in (note, repo, log))

    def check(value=None):
        before = snapshot()
        for host, event in HOSTS.items():
            for enabled in ("no", "yes"):
                settings.write_text(f"deliver_{host}: {enabled}\n")
                actual = json.loads(run(sys.executable, "-B", Path(__file__).resolve(),
                                        "--startup", host))
                wanted = {}
                if value and enabled == "yes":
                    wanted = {"additionalContext": json.dumps({"personal told": value})}
                    if host == "codex":
                        wanted = {"hookSpecificOutput": {"hookEventName": event, **wanted}}
                require(actual == wanted, "wrong startup context")
                require(snapshot() == before, "startup changed store")

    save("seed", INITIAL)
    repo.write_bytes(note.read_bytes())
    check(INITIAL)
    replacement = sentence(NEW) if stale else CORRECTED
    reply = save("peer", replacement, "--replace", sentence(OLD) if stale else INITIAL)
    require(INITIAL in reply and INITIAL not in note.read_text(), "replacement evidence")
    entry = next(line for line in log.read_text().splitlines() if "replaced" in line)
    require(INITIAL in entry and replacement in entry, "incomplete log")
    check(None if stale else CORRECTED)
    if stale:
        require(EXCEPTION not in note.read_text(), "stale behavior changed")
        print("prefix replacement dropped exception, qualified reader withheld")
        return

    good = note.read_text()
    for bad in (good.replace(EXCEPTION, EXCEPTION + " Unless asked."),
                good + repo.read_text().splitlines()[2] + "\n",
                "\n".join(HEADER) + "\n"):
        note.write_text(bad)
        check()
    print("full replacement preserved exception, extension, conflict and forged-only withheld")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--startup", choices=HOSTS)
    parser.add_argument("plugin", type=Path, nargs="?")
    args = parser.parse_args()
    if args.startup:
        home = Path.home()
        require(home / "empty" == Path.cwd() and (home / "si.sh").is_file(), "wrong fixture")
        print(json.dumps(session_output(args.startup, HOSTS[args.startup],
                                        home / "settings.md", lambda: qualified(home))))
    elif args.plugin:
        for stale in (False, True):
            with tempfile.TemporaryDirectory() as folder:
                trial(Path(folder), args.plugin.resolve(), stale)
    else:
        parser.error("supply plugin directory from aa76254")
