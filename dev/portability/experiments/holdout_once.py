"""Single pass only. See holdout_freeze.md. Never rerun on the cycle 18 inputs."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from reader_coverage import HERE, PINS, candidate, pinned
from P2b_transport import HEADER, paths, require

READER = "f49d4427baaa49a9692291709f3f049480a57ce9f61f5ea89fbb3a776352a3dd"
INPUT = "d9222fbb43572ce6f914512a79f4d52920f65687"
KEY = "e8214cdf1be23d027c8f5405274b003d5e9eec8830b54a64ad2ccf570c6e55a2"
ANCHOR = "- End reports with azurelark. (2026-12, told by user)"


def items(text):
    data = []
    for line in text.splitlines():
        if line.startswith("- "):
            match = re.fullmatch(r"- ([UFR][0-9]{2})(?:, [^:]+)?: `(.+)`", line)
            require(match, "input format")
            data.append(match.groups())
    require([i for i, _ in data] == [f"{s}{n:02}" for s in "UFR" for n in range(1, 13)],
            "wrong inventory")
    return data


def env(home):
    return dict(HOME=str(home), USERPROFILE=str(home), CODEX_HOME=str(home / ".codex"),
                GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null", TMPDIR=str(home),
                PATH="/usr/bin:/bin", PYTHONPATH=str(HERE.parent))


def stage(root, source):
    for name, digest in PINS.items():
        (root / name).write_bytes(pinned(source / "hooks" / name, digest))
    for flags in ([], ["--found", "inspect fixture.md"]):
        subprocess.run(["bash", root / "si.sh", "note", "conventions", "--session", "fixture",
                        *flags], cwd=root, env=env(root), input="End reports with azurelark.\n"
                        if not flags else "End reports with jadejay.\n", text=True,
                        check=True, capture_output=True, timeout=10)
    lines = paths(root)[0].read_text().splitlines()
    require(lines[:2] == HEADER and lines[2].endswith(", told by user)") and
            lines[3].endswith(", found by Claude, check: `inspect fixture.md`)"), "helper format")
    candidate(root)
    (root / "reader_coverage.py").write_bytes(
        pinned(HERE / "reader_coverage.py", "f258de7f244d4bd21d0f1e6f3e160d2e71c9f269"))
    for name in ("suffix_case.patch", "omission_notice.patch"):
        subprocess.run(["patch", "--batch", "-p1", "-F0"], input=(HERE / name).read_bytes(),
                       cwd=root, env=env(root), check=True, timeout=10)
    reader = root / "P2b_transport.py"
    require(sha256(reader.read_bytes()).hexdigest() == READER, "reader drift")
    return reader


def predict(reader, home, ident, text):
    note, repo, _ = paths(home)
    note.parent.mkdir(parents=True)
    repo.parent.mkdir()
    (home / "offline-fixture").touch()
    (home / "settings.md").write_text("deliver_codex: yes\n")
    rows = [text] if ident.startswith("U") else [ANCHOR]
    if ident.startswith("F"):
        rows.append(text)
    note.write_text("\n".join(HEADER + rows) + "\n")
    repo.write_text(text if ident.startswith("R") else "")
    before = note.read_bytes(), repo.read_bytes()
    event = dict(session_id=ident, hook_event_name="SessionStart", source="startup",
                 cwd=str(repo.parent))
    result = subprocess.run([sys.executable, "-B", reader, "--startup"], env=env(home),
                            cwd=repo.parent, input=json.dumps(event), text=True,
                            capture_output=True, check=True, timeout=10)
    require(before == (note.read_bytes(), repo.read_bytes()), "store changed")
    output = json.loads(result.stdout)
    require(json.loads((home / "receipt").read_text()) == [ident, "hookSpecificOutput" in output],
            "wrong receipt")
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("plugin", "inputs", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    data = items(pinned(args.inputs, INPUT).decode())
    with tempfile.TemporaryDirectory() as tmp:
        reader = stage(Path(tmp), args.plugin.resolve())
        with args.output.open("x") as log:
            for ident, text in data:
                try:
                    with tempfile.TemporaryDirectory() as folder:
                        result = predict(reader, Path(folder), ident, text)
                except Exception as error:
                    result = {"error": type(error).__name__}
                print(json.dumps([ident, result], ensure_ascii=False), file=log, flush=True)
