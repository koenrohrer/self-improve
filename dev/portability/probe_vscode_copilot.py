"""Offline VS Code Copilot harness contract. No editor, model or installation.
Run python3 dev/portability/probe_vscode_copilot.py. Never install these deny-only hooks.
https://code.visualstudio.com/docs/agent-customization/hooks
https://docs.github.com/en/copilot/reference/hooks-reference
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import probe_codex_cli as cli
import probe_pretool as guard
from test_delivery import HELPER, session_output
from test_pause import prompt_input


def startup():
    home = Path.home()
    if not (home / "offline-fixture").is_file() or home / ".copilot" != Path(os.environ["COPILOT_HOME"]):
        raise RuntimeError("disposable profile required")

    def load():
        note = home / ".claude/rules/violetchartfixture.md"
        if note.is_symlink() or not note.is_file():
            return ""
        return cli.frame(note.read_text(encoding="utf-8"))

    try:
        event = json.load(sys.stdin, object_pairs_hook=guard.unique_fields)
        if (not isinstance(event, dict) or "sessionId" not in event
                or event.get("source") not in ("startup", "new", "resume")
                or any(k in event for k in ("toolName", "toolArgs", "hook_event_name"))
                or event.get("cwd") != str(Path.cwd())):
            return {}
        prompt_input("copilot", dict(event, prompt=""))
        return session_output("copilot", "sessionStart",
                              home / ".claude/self-improve/settings.md", load)
    except (ValueError, OSError, RecursionError, cli.Withheld):
        return {}


class CopilotHarness(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="editor fixture ")
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.work = self.home / "empty project"
        self.work.mkdir()
        (self.home / "offline-fixture").touch()
        config = self.home / ".copilot/hooks/fixture.json"
        config.parent.mkdir(parents=True)
        self.env = dict(PATH=os.environ["PATH"], HOME=tmp.name, USERPROFILE=tmp.name,
                        COPILOT_HOME=str(self.home / ".copilot"), CODEX_HOME=str(self.home / ".codex"))
        self.settings = self.home / ".claude/self-improve/settings.md"
        self.settings.parent.mkdir(parents=True)
        self.note = self.home / ".claude/rules/violetchartfixture.md"
        self.log = self.settings.with_name("log.md")

        def command(script, mode):
            return [{"type": "command", "exec": sys.executable,
                     "args": [str(Path(script).resolve()), mode]}]

        config.write_text(json.dumps({"version": 1, "hooks": {
            "sessionStart": command(__file__, "--startup"),
            "preToolUse": command(guard.__file__, "--copilot-native")}}))
        self.hooks = json.loads(config.read_text())["hooks"]
        self.assertEqual(set(self.hooks), {"sessionStart", "preToolUse"})

    def helper(self, *args, line=""):
        return subprocess.run(["bash", str(HELPER), *args], input=line + "\n",
                              cwd=self.work, env=self.env, capture_output=True,
                              text=True, check=True, timeout=6).stdout

    def invoke(self, name, **fields):
        handler, = self.hooks[name]
        event = dict(cwd=str(self.work), timestamp=1, sessionId="sample")
        event.update(fields)

        def snapshot():
            return [p.read_bytes() if p.exists() else None for p in (self.note, self.log)]

        before = snapshot()
        reply = subprocess.run([handler["exec"], *handler["args"]], input=json.dumps(event),
                               cwd=self.work, env=self.env, text=True, capture_output=True,
                               timeout=6, check=True)
        self.assertEqual(before, snapshot())
        self.assertEqual(reply.stderr, "")
        self.assertEqual(len(reply.stdout.splitlines()), 1)
        return json.loads(reply.stdout)

    def test_delivery(self):
        args = ("note", "violetchartfixture", "--session", "copilot-sample")
        self.helper(*args, line=cli.MARKER)
        for settings in ("", "deliver_codex: yes", "deliver_copilot: yes\ndeliver_copilot: no"):
            self.settings.write_text(settings + "\n")
            self.assertEqual(self.invoke("sessionStart", source="startup"), {})
        self.settings.write_text("deliver_copilot: yes\n")
        for fields in ({"sessionId": ""}, {"session_id": "other"}, {"source": "unknown"},
                       {"toolArgs": "{}"}, {"cwd": str(self.home)}):
            self.assertEqual(self.invoke("sessionStart", **dict({"source": "new"}, **fields)), {})
        expected = {"additionalContext": cli.frame(self.note.read_text())}
        self.assertIn(cli.MARKER, expected["additionalContext"])
        self.assertEqual(self.invoke("sessionStart", source="new", initialPrompt="unrelated"), expected)
        self.helper(*args, "--replace", cli.MARKER, line=cli.CORRECTED)
        resumed = self.invoke("sessionStart", source="resume", sessionId="other")
        self.assertEqual(resumed, {"additionalContext": cli.frame(self.note.read_text())})
        self.assertIn(cli.CORRECTED, resumed["additionalContext"])
        self.assertNotIn(cli.MARKER, resumed["additionalContext"])
        self.settings.write_text("deliver_copilot: no\n")
        self.assertEqual(self.invoke("sessionStart", source="resume"), {})
        self.settings.write_text("deliver_copilot: yes\n")
        self.note.write_text("x" * cli.LIMIT)
        self.assertEqual(self.invoke("sessionStart", source="startup"), {})

    def test_pause(self):
        def check(reason, **fields):
            reply = self.invoke("preToolUse", toolName="bash",
                                toolArgs=json.dumps({"sessionId": "other", "asked": True,
                                                     "command": "printf fixture"}), **fields)
            self.assertEqual(reply, {"permissionDecision": "deny", "permissionDecisionReason": reason})

        self.helper("pause", "codex-sample")
        check(guard.CONTROL)
        self.helper("pause", "copilot-sample")
        check(guard.REASON)
        check(guard.CONTROL, sessionId="other")
        check(guard.INVALID, session_id="other")
        self.helper("resume", "copilot-sample")
        check(guard.CONTROL)


if __name__ == "__main__":
    if sys.argv[1:] == ["--startup"]:
        print(json.dumps(startup()))
    else:
        unittest.main()
