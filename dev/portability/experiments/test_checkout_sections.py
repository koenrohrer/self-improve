"""Run test_checkout_sections.py with the edd58cd plugin directory."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from active_topics import CONTRACT, LOCAL, checkout, select, session_output
from checkout_sections import reviewed_rows
from test_topic_budget import PINS, pinned, require


def trial(home, source):
    work, other, hooks = home / "work", home / "other", home / "plugin/hooks"
    env = dict(HOME=str(home), USERPROFILE=str(home), PATH="/usr/bin:/bin", TMPDIR=str(home),
               GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null", SELF_IMPROVE_TODAY="2026-12-21")
    for root in (work, other):
        root.mkdir()
        subprocess.run(["git", "init", "-q"], cwd=root, env=env, check=True)
        (root / ".git/info/exclude").write_text("/" + LOCAL + "\n")
    hooks.mkdir(parents=True)
    for name, digest in PINS.items():
        (hooks / name).write_bytes(pinned(source / "hooks" / name, digest))
    path = work / LOCAL

    def seed(value):
        result = subprocess.run(["bash", hooks / "si.sh", "note", "repo", "--session", "seed"],
                                input=value + "\n", cwd=work, env=env, text=True, capture_output=True,
                                check=True, timeout=10)
        require(result.stdout.startswith("Saved:"), "helper")
        return path.read_text().splitlines()[-1]

    row = seed("Use amber labels.")
    hidden = seed("Use hidden labels.")
    settings = home / "settings.md"
    settings.write_text("deliver_codex: yes\ndeliver_copilot: yes\n")
    examples = [
        (["<!-- managed by self-improve -->", "# Notes", row], True),
        (["<!-- draft -->", "## Project notes", row], True),
        (["# Self-improve", row], True),
        (["<!--", hidden, "-->", row], True),
        (["````md", hidden, "```", hidden, "`````", row], True),
        (["  ~~~", "```", hidden, "~~~", row], True),
        (["~~~", hidden, "~~~ trailing", row], False),
        (["```", hidden, "    ```", row], False),
        (["<!--", hidden, row], False),
        (["<!-- note --> <!--", hidden, row], False),
        (["# Archive", "# Notes", row], False),
        (["# Examples", row], False),
        (["<details>", row], False),
        (["- demo <!--", hidden, row], False),
    ]
    for host, event in (("codex", "SessionStart"), ("copilot", "sessionStart")):
        for lines, recover in examples:
            raw = ("\r\n".join(lines) + "\r\n").encode()
            path.write_bytes(raw)
            (other / LOCAL).write_bytes(raw)
            approvals = {(host, str(work)): sha256(raw).hexdigest()}
            require(checkout(home, host, other, approvals) == [], "wrong repo")
            original = checkout(home, host, work, approvals)
            baseline = select([], original, "", [])
            require(bool(baseline) == (lines[0] in ("<details>", "- demo <!--")), "baseline drift")
            notices = []
            out = session_output(host, event, settings,
                                 lambda: select([], reviewed_rows(original), "", notices))
            expected = dict(user=[], observations=[], checkout=[["user", row]], repository="")
            frame = out.get("hookSpecificOutput", out).get("additionalContext", "")
            require(frame == (CONTRACT + json.dumps(expected, separators=(",", ":")) if recover else ""),
                    "selection mismatch")
            lost = len(lines) - int(recover)
            nums = ", ".join(map(str, range(1, lost + 1)))
            require(notices == [f"{LOCAL} loaded {int(recover)}, skipped {lost} (lines {nums}).",
                                "No personal lines loaded."], "counts or line numbers")
            require(path.read_bytes() == raw, "mutated")
            path.write_bytes(raw + b"\n")
            try:
                checkout(home, host, work, approvals)
            except ValueError as error:
                require(str(error) == "new review required", "unexpected rejection")
            else:
                raise RuntimeError("stale digest accepted")
        print(host, len(examples), "cases passed")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        trial(Path(tmp).resolve(), Path(sys.argv[1]).resolve())
