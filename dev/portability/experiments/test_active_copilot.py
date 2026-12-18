"""Run test_active_copilot.py with the plugin from edd58cd."""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from P2b_registration import config, load, payload
from P2b_copilot import DIALECTS, unique_fields
from test_topic_budget import PINS, pinned, require
from active_topics import CONTRACT, LOCAL


def trial(home, source, event, form):
    work = home / "empty"
    directory = home / ".copilot/hooks"
    hooks = home / "plugin/hooks"
    for path in (work, directory, hooks):
        path.mkdir(parents=True)
    for name, digest in PINS.items():
        (hooks / name).write_bytes(pinned(source / "hooks" / name, digest))
    script = directory / "reader's startup hook.py"
    script.symlink_to(Path(__file__).resolve().with_name("active_copilot.py"))
    (home / "offline-fixture").touch()
    (directory / "preference.json").write_text(json.dumps(config(script, event, form)))
    env = dict(PATH=os.environ["PATH"], HOME=str(home), USERPROFILE=str(home),
               TMPDIR=str(home), COPILOT_HOME=str(directory.parent), PYTHONDONTWRITEBYTECODE="1",
               GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null")

    def execute(argv, text, root=work):
        result = subprocess.run(argv, input=text, cwd=root, env=env, text=True,
                                capture_output=True, timeout=10, check=True)
        require(not result.stderr, "diagnostic leaked")
        return result.stdout

    def save(topic, text, *flags):
        reply = execute(["bash", hooks / "si.sh", "note", topic, "--session", "test", *flags],
                        text + "\n")
        require(reply.startswith("Saved:"), "seed")
        path = work / LOCAL if topic == "repo" else home / ".claude/rules" / (topic + ".md")
        return path.read_text().splitlines()[-1]

    other = home / "other"
    other.mkdir()
    for root in (work, other):
        execute(["git", "init", "-q"], "", root)
        (root / ".git/info/exclude").write_text("/" + LOCAL + "\n")
    personal = save("ledger", "Use café labels.")
    save("about-me", "Prefer late previews.")
    project = save("repo", "Use blue headings.")
    path = work / LOCAL
    original = path.read_bytes()
    (other / LOCAL).write_bytes(original)
    digest = home / "reviewed.sha256"
    approval = sha256(original).hexdigest()
    digest.write_text(approval)
    settings = home / "settings.md"
    old = "deliver_copilot: yes\n"
    enabled = old + "active_topics_copilot: yes\n"
    settings.write_text(enabled)
    seq = 0

    def snapshot():
        return {p: p.read_bytes() for p in home.rglob("*") if p.is_file() and not p.is_symlink()}

    def check(root=work, local=False, fault="", disabled=False, notice=""):
        nonlocal seq
        seq += 1
        before = snapshot()
        dialect, argv = load(directory, script, event, form)
        data = payload(dialect, root, "startup", seq)
        data["initialPrompt" if dialect == "sessionStart" else "initial_prompt"] = "never echo this"
        if fault in ("resume", "new"):
            data["source"] = fault
        if fault == "mixed":
            data.update(sessionId="first", session_id="second")
        if fault == "foreign":
            data["cwd"] = str(home)
        if fault == "subagent":
            data["agentId" if event == "sessionStart" else "agent_id"] = "nested"
        if fault == "format":
            data["timestamp"] = "bad" if event == "sessionStart" else 12
        if fault == "prompt":
            argv = [sys.executable, script, "--hook", "userPromptSubmitted"]
        raw = json.dumps(data)
        if fault == "duplicate":
            raw = '{"source":"resume",' + raw[1:]
        output = execute(argv, raw, root)
        wanted = {}
        if not fault and not disabled:
            fields = dict(user=[["ledger.md", personal]], observations=[],
                          checkout=[["user", project]] if local else [], repository="")
            wanted["additionalContext"] = CONTRACT + json.dumps(fields, ensure_ascii=False,
                                                                 separators=(",", ":"))
        require(len(output.splitlines()) == 1 and json.loads(output, object_pairs_hook=unique_fields)
                == wanted, "wrong hook payload")
        if not fault:
            preview = "Preview unavailable." if disabled else (
                f"Fresh startup preview. Personal: 1. Checkout: {int(local)}." + notice)
            actual = execute([sys.executable, script, "--preview"], "", root)
            require(actual == preview + "\n", "wrong preview")
        require(before == snapshot(), "persistent state changed")

    check(local=True)
    check(other)
    for fault in ("resume", "new", "mixed", "foreign", "subagent", "format", "duplicate", "prompt"):
        check(fault=fault)
    path.write_bytes(original.replace(b"blue", b"green"))
    check(notice=" CLAUDE.local.md unavailable.")
    path.write_bytes(original)
    digest.unlink()
    check()
    digest.write_text(approval)
    settings.write_text(old)
    check(disabled=True)
    settings.write_text(enabled)
    check(local=True)
    print(event, form, seq, "commands and six previews passed")


if __name__ == "__main__":
    for dialect in DIALECTS:
        for form in ("exec", "command"):
            with tempfile.TemporaryDirectory(prefix="topic fixture ") as folder:
                trial(Path(folder), Path(sys.argv[1]).resolve(), dialect, form)
