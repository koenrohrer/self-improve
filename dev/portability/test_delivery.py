"""Offline D1/F16 contract with synthetic settings and disposable notes.

Only the trusted launcher selects host and settings. The loader stands for
all note-derived text, including index lines, topic names and reminders.
No live installation, skill substitution or model visibility is tested.
https://learn.chatgpt.com/docs/hooks
https://docs.github.com/en/copilot/reference/hooks-reference
"""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import Mock

if __package__:
    from .test_pause import HELPER
else:
    from test_pause import HELPER


def session_output(host, event, settings, load_context):
    """Probe two documented command hook shapes. No prompt fallback."""
    if (host, event) not in (("codex", "SessionStart"), ("copilot", "sessionStart")):
        return {}
    try:
        lines = settings.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError):
        return {}
    # Proposed test syntax only. Ambiguous settings never enable delivery.
    key = "deliver_" + host
    entries = [line for line in lines if line.strip().lower().startswith(key)]
    if entries != [key + ": yes"]:
        return {}
    context = load_context()
    if not isinstance(context, str) or not context.strip():
        return {}
    if host == "copilot":
        return {"additionalContext": context}
    return {"hookSpecificOutput": {"hookEventName": event, "additionalContext": context}}


class Delivery(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="delivery probe ")
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.settings = self.home / ".claude/self-improve/settings.md"
        self.settings.parent.mkdir(parents=True)

    def test_no_consent_no_lookup(self):
        loader = Mock(side_effect=AssertionError("touched private context"))
        for host, event in (("codex", "SessionStart"), ("copilot", "sessionStart")):
            key = ("deliver_" + host + ": ").encode()
            for value in (None, b"", key + b"no", key + b"yes please",
                          key + b"yes\n" + key + b"no", key + b"yes\n\xff"):
                with self.subTest(host=host, value=value):
                    self.settings.unlink(missing_ok=True)
                    if value is not None:
                        self.settings.write_bytes(value)
                    self.assertEqual(session_output(host, event, self.settings, loader), {})
        loader.assert_not_called()

    def test_copilot_prompt_does_not_read_context(self):
        self.settings.write_text("deliver_copilot: yes\n")
        loader = Mock()
        for event in ("userPromptSubmitted", "UserPromptSubmit"):
            self.assertEqual(session_output("copilot", event, self.settings, loader), {})
        loader.assert_not_called()

    def test_host_isolation_and_revocation(self):
        subprocess.run(["bash", str(HELPER), "note", "conventions", "--session", "fixture"],
                       input="Chart labels use blue.\n", text=True, check=True, timeout=10,
                       env=dict(PATH=os.environ["PATH"], HOME=str(self.home),
                                USERPROFILE=str(self.home)), cwd=self.home, capture_output=True)
        note = self.home / ".claude/rules/conventions.md"
        log = self.settings.parent / "log.md"
        before = (note.read_bytes(), log.read_bytes())
        context = note.read_text()
        self.assertIn("Chart labels use blue.", context)
        cases = {"codex": ("SessionStart", {"hookSpecificOutput": {
                    "hookEventName": "SessionStart", "additionalContext": context}}),
                 "copilot": ("sessionStart", {"additionalContext": context})}
        for approved in cases:
            loader = Mock(side_effect=note.read_text)
            self.settings.write_text(f"deliver_{approved}: yes\n")
            for host, (event, expected) in cases.items():
                output = session_output(host, event, self.settings, loader)
                self.assertEqual(json.loads(json.dumps(output)), expected if host == approved else {})
            self.settings.write_text(f"deliver_{approved}: no\n")
            self.assertEqual(session_output(approved, cases[approved][0], self.settings, loader), {})
            loader.assert_called_once_with()
            self.assertEqual((note.read_bytes(), log.read_bytes()), before)


if __name__ == "__main__":
    unittest.main()
