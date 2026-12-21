"""Synthetic checks against the pinned helper at edd58cd."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

from reader_coverage import pinned
from topic_budget import HEADER, LABEL, LIMIT, TOPICS, startup
from P2b_transport import require

PINS = {"si.sh": "03e5a6ab9950325f6ad70002b848bf40a029aa23",
        "secret-guard.sh": "9d27cc1f6eed463294ac7396036e8cb365448380"}
W, C, A = TOPICS


def trial(home, source, host, event):
    settings = home / "settings.md"
    rules = home / ".claude/rules"
    rules.mkdir(parents=True)
    work = home / "empty"
    work.mkdir()
    hooks = home / "plugin/hooks"
    hooks.mkdir(parents=True)
    for name, digest in PINS.items():
        (hooks / name).write_bytes(pinned(source / "hooks" / name, digest))
    env = dict(HOME=str(home), USERPROFILE=str(home), PATH="/usr/bin:/bin", TMPDIR=str(home),
               GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null")

    def save(topic, text, *flags):
        result = subprocess.run(["bash", hooks / "si.sh", "note", topic, "--session",
                                 "test", *flags], input=text + "\n", env=env, cwd=work,
                                text=True, check=True, capture_output=True, timeout=10)
        require(result.stdout.startswith("Saved:"), "helper failed")

    style, conv, about = [rules / (name + ".md") for name in TOPICS]
    alternate = rules / "conventions-notes.md"
    conv.write_text("# Private file\nNever send this.\n")
    save(W, "Use café labels unless printing.")
    save(W, "Ask before changing café labels.")
    save(W, "Preview is local.", "--found", "inspect preview.md")
    save(C, "Keep the footnote.")
    save(A, "Prefer afternoon reviews.")
    save("unlisted", "Outside the selection.")
    old, new, found = style.read_text().splitlines()[2:]
    rule, = alternate.read_text().splitlines()[2:]
    private, = about.read_text().splitlines()[2:]
    consent = f"deliver_{host}: yes\n"
    allow = f"about_me_{host}: yes\n"
    peer = "copilot" if host == "codex" else "codex"
    settings.write_text(consent)

    def snapshot():
        return {p: p.read_bytes() for p in (home / ".claude").rglob("*")
                if p.is_file() and not p.is_symlink()}

    def check(users, observations, warning="", repo="", expected_repo="", extra=False):
        before = snapshot()
        with patch("topic_budget.os.open", wraps=os.open) as calls:
            output, local = startup(host, event, settings, home, repo)
        names = [str(c.args[0]) for c in calls.call_args_list]
        expected = [str(home), ".claude", "rules", "working-style.md", "conventions.md"]
        if conv.read_bytes().startswith(b"# Private"):
            expected.append("conventions-notes.md")
        if extra:
            expected.append("about-me.md")
        require(names == expected, "unexpected lookup")
        require(local == warning, "notice mismatch " + local)
        if host == "codex" and warning:
            require(output.pop("systemMessage") == warning, "missing Codex warning")
        wanted = {"user": users, "observations": observations, "repository": expected_repo}
        context = LABEL + json.dumps(wanted, ensure_ascii=False, separators=(",", ":"))
        require(len(context.encode()) <= LIMIT, "test overflow")
        envelope = {"additionalContext": context}
        if host == "codex":
            envelope = {"hookSpecificOutput": {"hookEventName": event, **envelope}}
        require(output == envelope and before == snapshot(), "payload or store mismatch")
        return len(context.encode())

    with patch("topic_budget.os.open", side_effect=AssertionError("private lookup")):
        settings.write_text(allow)
        require(startup(host, event, settings, home) == ({}, ""), "no consent")
        settings.write_text(consent)
        require(startup(host, "userPromptSubmitted", settings, home) == ({}, ""), "prompt")
        with patch.object(Path, "read_text", side_effect=[consent, allow]):
            require(startup(host, event, settings, home) == ({}, ""), "revocation")
    users = [[W, new], [W, old], [C, rule]]
    for flags in ("", f"about_me_{peer}: yes\n", allow + allow):
        settings.write_text(consent + flags)
        check(users, [[W, found]], repo=rule, expected_repo=rule)
    settings.write_text(consent + allow)
    check(users + [[A, private]], [[W, found]], extra=True)
    settings.write_text(consent)

    def put(path, topic, *rows):
        path.write_text("\n".join([HEADER[0], TOPICS[topic], *rows]) + "\n")

    put(conv, C, old)
    check([[W, new], [W, old], [C, old]], [[W, found]])
    put(conv, W, rule)
    check([[W, new], [W, old]], [[W, found]], "conventions unavailable.")
    conv.unlink()
    conv.symlink_to(about)
    check([[W, new], [W, old]], [[W, found]], "conventions unavailable.")
    conv.unlink()
    put(conv, C)
    put(style, W, new)
    remaining = LIMIT - check([[W, new]], [])
    exact = new.replace("Ask", "Ask" + "x" * remaining)
    put(style, W, exact)
    require(check([[W, exact]], []) == LIMIT, "boundary")
    put(style, W, found, old, exact.replace("Ask", "Askx"))
    put(conv, C, rule)
    check([[W, old], [C, rule]], [[W, found]], "working-style loaded 2, skipped 1 (lines 5).")
    put(style, W, found, old, exact)
    check([[W, exact]], [], "working-style loaded 1, skipped 2 (lines 3, 4). "
          "conventions loaded 0, skipped 1 (lines 3). Repository text skipped.", repo=rule)
    put(style, W, found)
    put(conv, C, rule)
    size = len((LABEL + json.dumps({"user": [[C, rule]], "observations": [], "repository": ""},
                                    separators=(",", ":"))).encode())
    large = rule.replace("Keep", "Keep" + "x" * (LIMIT - size))
    put(conv, C, large)
    check([[C, large]], [], "working-style loaded 0, skipped 1 (lines 3).")
    rules.rename(home / "linked")
    rules.symlink_to(home / "linked", target_is_directory=True)
    out, notice = startup(host, event, settings, home)
    require(not out.get("additionalContext") and not out.get("hookSpecificOutput")
            and notice == "Personal topics unavailable. No context loaded.", "linked directory")
    print(host, "topic selection verified")


if __name__ == "__main__":
    for host, event in (("codex", "SessionStart"), ("copilot", "sessionStart")):
        with tempfile.TemporaryDirectory() as directory:
            trial(Path(directory), Path(sys.argv[1]).resolve(), host, event)
