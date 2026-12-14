"""Offline prompt boundary probe. Run with python3 dev/portability/test_pause.py.

Exercise the real helper in a temporary home. Synthetic inputs follow
https://developers.openai.com/codex/hooks and
https://docs.github.com/en/copilot/reference/hooks-reference .
Only the pause instruction in stdout is tested. Copilot drops command hook
output for userPromptSubmitted. Verify delivery separately before use.
Next: test context delivery in each host and check enforcement at note write.
"""
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest

HELPER = Path(__file__).resolve().parents[2] / "plugin/hooks/si.sh"
PAUSED = "saving is paused for this session"


def prompt_input(host, event):
    """Prototype only. Give each host a separate session namespace."""
    if host not in ("codex", "copilot"):
        raise ValueError("unknown host")
    ids = [event[k] for k in ("sessionId", "session_id") if k in event]
    if len(ids) != 1 or not isinstance(ids[0], str):
        raise ValueError("expected one session identifier")
    sid = host + "-" + ids[0]
    # si.sh clean_id strips punctuation and truncates at 80. Avoid aliases.
    if not re.fullmatch(r"[A-Za-z0-9_-]+", ids[0]) or len(sid) > 80:
        raise ValueError("unrepresentable session identifier")
    return dict(session_id=sid, cwd=event["cwd"], prompt=event["prompt"])


class PauseProbe(unittest.TestCase):
    def setUp(self):
        home = tempfile.TemporaryDirectory(prefix="si probe ")
        self.addCleanup(home.cleanup)
        self.home = home.name

    def run_helper(self, *args, event=None):
        return subprocess.run(
            ["bash", str(HELPER), *args], cwd=self.home,
            env=dict(PATH=os.environ["PATH"], HOME=self.home, USERPROFILE=self.home),
            input=json.dumps(event or {}), text=True, capture_output=True,
            check=True, timeout=10,
        ).stdout

    def test_pause_and_resume(self):
        for host, key in (("codex", "session_id"), ("copilot", "sessionId"),
                          ("copilot", "session_id")):
            with self.subTest(host=host, key=key):
                raw = {key: "example-1", "cwd": self.home,
                       "prompt": "Always use blue for charts."}
                event = prompt_input(host, raw)
                self.run_helper("pause", event["session_id"])
                self.assertIn(PAUSED, self.run_helper("prompt", event=event))
                other = "codex" if host == "copilot" else "copilot"
                other_event = prompt_input(other, dict(session_id="example-1", cwd=self.home, prompt=raw["prompt"]))
                active = self.run_helper("prompt", event=other_event)
                self.assertTrue(active.strip())
                self.assertNotIn(PAUSED, active)
                self.run_helper("resume", event["session_id"])
                resumed = self.run_helper("prompt", event=event)
                self.assertTrue(resumed.strip())
                self.assertNotIn(PAUSED, resumed)

    def test_reject_ambiguous_or_lossy_ids(self):
        for fields in ({}, {"sessionId": None}, {"session_id": ""},
                       {"session_id": "a", "sessionId": "b"},
                       {"sessionId": "a.b"}, {"session_id": "a" * 81}):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                prompt_input("copilot", dict(fields, cwd=self.home, prompt="test"))


if __name__ == "__main__":
    unittest.main()
