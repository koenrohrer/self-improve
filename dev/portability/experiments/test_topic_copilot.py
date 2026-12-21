"""Run test_topic_copilot.py with the plugin from edd58cd."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from P2b_registration import config, load, payload
from P2b_copilot import DIALECTS, unique_fields
from test_topic_budget import PINS, pinned, require
from topic_budget import LABEL


def trial(home, source, event, form):
    work = home / "empty"
    directory = home / ".copilot/hooks"
    hooks = home / "plugin/hooks"
    for path in (work, directory, hooks):
        path.mkdir(parents=True)
    for name, digest in PINS.items():
        (hooks / name).write_bytes(pinned(source / "hooks" / name, digest))
    script = directory / "reader's startup hook.py"
    script.symlink_to(Path(__file__).resolve().with_name("topic_copilot.py"))
    (home / "offline-fixture").touch()
    (directory / "preference.json").write_text(json.dumps(config(script, event, form)))
    env = dict(PATH=os.environ["PATH"], HOME=str(home), USERPROFILE=str(home),
               TMPDIR=str(home), COPILOT_HOME=str(directory.parent), PYTHONDONTWRITEBYTECODE="1",
               GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null")

    def execute(argv, text):
        result = subprocess.run(argv, input=text, cwd=work, env=env, text=True,
                                capture_output=True, timeout=10, check=True)
        require(not result.stderr, "diagnostic leaked")
        return result.stdout

    def save(topic, text, *flags):
        reply = execute(["bash", hooks / "si.sh", "note", topic, "--session", "test", *flags],
                        text + "\n")
        require(reply.startswith("Saved:"), "seed")
        return (home / ".claude/rules" / (topic + ".md")).read_text().splitlines()[-1]

    style = save("working-style", "Keep the résumé intact.")
    found = save("conventions", "The preview is local.", "--found", "inspect demo.md")
    private = save("about-me", "Prefer late previews.")
    settings = home / "settings.md"
    normal = "deliver_copilot: yes\n"
    settings.write_text(normal)
    enabled = [["working-style", style]]
    observations = [["conventions", found]]
    seq = 0

    def snapshot():
        return {p: p.read_bytes() for p in home.rglob("*") if p.is_file() and not p.is_symlink()}

    def check(users=(), facts=(), fault="", preview=None):
        nonlocal seq
        seq += 1
        before = snapshot()
        dialect, argv = load(directory, script, event, form)
        data = payload(dialect, work, "startup", seq)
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
        raw = json.dumps(data)
        if fault == "duplicate":
            raw = '{"source":"resume",' + raw[1:]
        output = execute(argv, raw)
        wanted = {}
        if users or facts:
            fields = {"user": list(users), "observations": list(facts), "repository": ""}
            wanted["additionalContext"] = LABEL + json.dumps(fields, ensure_ascii=False,
                                                             separators=(",", ":"))
        require(len(output.splitlines()) == 1 and json.loads(output, object_pairs_hook=unique_fields)
                == wanted, "wrong hook payload")
        if preview:
            actual = execute([sys.executable, script, "--preview"], "")
            require(actual == preview + "\n", "wrong preview")
        require(before == snapshot(), "persistent state changed")

    prefix = "Fresh startup preview. Personal lines selected: "
    check(enabled, observations, preview=prefix + "2.")
    for fault in ("resume", "new", "mixed", "foreign", "subagent", "format", "duplicate"):
        check(fault=fault)
    settings.write_text(normal + "about_me_copilot: yes\n")
    check(enabled + [["about-me", private]], observations, preview=prefix + "3.")
    settings.write_text("deliver_codex: yes\n")
    check(preview="Preview unavailable.")
    settings.write_text(normal)
    note = home / ".claude/rules/conventions.md"
    note.write_text(note.read_text().replace(found, found[:-1]))
    skipped = "conventions loaded 0, skipped 1 (lines 3)."
    check(enabled, preview=prefix + "1. " + skipped)
    other = note.with_name("working-style.md")
    other.write_text(other.read_text().replace("Keep", "Keep" + "x" * 8192))
    check(preview=prefix + "0. working-style loaded 0, skipped 1 (lines 3). " +
          skipped + " No personal lines loaded.")
    print(event, form, seq, "commands and five previews passed")


if __name__ == "__main__":
    for dialect in DIALECTS:
        for form in ("exec", "command"):
            with tempfile.TemporaryDirectory(prefix="topic fixture ") as folder:
                trial(Path(folder), Path(sys.argv[1]).resolve(), dialect, form)
