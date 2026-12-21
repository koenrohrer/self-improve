"""Offline F1 probe. Run python3 dev/portability/test_write_pause.py.

The caller must supply a trusted host envelope. No model-provided arguments,
session fallback or implicit --asked override. This exercises a narrow helper path,
not arbitrary shell commands, direct edits or host hook delivery.
Next: capture sanitized pre-tool envelopes with host versions and verify
that direct writes cannot bypass a pause before enabling any host writes.
"""
import os
from pathlib import Path
import subprocess
import tempfile
import time
import unittest

if __package__:
    from .test_pause import HELPER, prompt_input
else:
    from test_pause import HELPER, prompt_input


def note_args(host, envelope):
    # Reuse the prompt probe's identity rules without trusting nested tool args.
    identity = {key: envelope[key] for key in ("session_id", "sessionId")
                if key in envelope}
    event = prompt_input(host, dict(identity, cwd=envelope["cwd"], prompt=""))
    return ["note", "conventions", "--session", event["session_id"]]


class WritePause(unittest.TestCase):
    def setUp(self):
        home = tempfile.TemporaryDirectory(prefix="write probe ")
        self.addCleanup(home.cleanup)
        self.home = Path(home.name)
        self.rules = self.home / ".claude/rules/conventions.md"
        self.log = self.home / ".claude/self-improve/log.md"

    def helper(self, *args, line=""):
        return subprocess.run(
            ["bash", str(HELPER), *args], cwd=self.home,
            env=dict(PATH=os.environ["PATH"], HOME=str(self.home),
                     USERPROFILE=str(self.home)), input=line + "\n",
            capture_output=True, text=True, timeout=10, check=True,
        ).stdout

    def snapshot(self):
        return tuple(p.read_bytes() if p.exists() else None
                     for p in (self.rules, self.log))

    def test_unbound_control(self):
        # Characterize the original gap. Revisit if the released helper changes.
        self.helper("pause", "codex-example")
        for args, line in [((), "Use blue charts."),
                           (("--session", ""), "Use square markers.")]:
            self.helper("note", "conventions", *args, line=line)
            for data in self.snapshot():
                self.assertIn(line.encode(), data)

    def test_write_boundary(self):
        for host, key in (("codex", "session_id"), ("copilot", "sessionId"),
                          ("copilot", "session_id")):
            with self.subTest(host=host, key=key):
                sid = host + "-example"
                event = {key: "example", "cwd": str(self.home),
                         "tool_input": {"session_id": "other", "asked": True}}
                args = note_args(host, event)
                self.helper("pause", sid)
                before = self.snapshot()
                reply = self.helper(*args, line="Use blue charts.")
                self.assertIn("saving is paused", reply)
                self.assertEqual(before, self.snapshot())
                self.helper("resume", sid)
                line = f"Use green markers for {host} {key}."
                self.helper(*args, line=line)
                for data in self.snapshot():
                    self.assertIn(line.encode(), data)
                    self.assertNotIn(b"Use blue charts.", data)

    def test_explicit_save_does_not_resume(self):
        # Released helper contract only. No claim about who authorized the flag.
        for host, key in (("codex", "session_id"), ("copilot", "sessionId")):
            with self.subTest(host=host):
                args = note_args(host, {key: "example", "cwd": str(self.home)})
                self.helper("pause", host + "-example")
                line = f"Use dotted lines for {host}."
                self.helper(*args, "--asked", line=line)
                saved = self.snapshot()
                for data in saved:
                    self.assertIn(line.encode(), data)
                reply = self.helper(*args, line="Use solid lines.")
                self.assertIn("saving is paused", reply)
                self.assertEqual(saved, self.snapshot())

    def test_pause_while_waiting_for_input(self):
        # Characterize this branch's helper. Trace only harmless fixture text.
        for host, key in (("codex", "session_id"), ("copilot", "sessionId")):
            with self.subTest(host=host):
                args = note_args(host, {key: "pipe", "cwd": str(self.home)})
                sid = host + "-pipe"
                trace = self.home / "trace"
                line = f"Use {host} triangles."
                env = dict(PATH=os.environ["PATH"], HOME=str(self.home),
                           USERPROFILE=str(self.home))
                with trace.open("w") as out, subprocess.Popen(
                        ["bash", "-x", str(HELPER), *args], cwd=self.home, env=env,
                        text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                        stderr=out) as proc:
                    try:
                        deadline = time.monotonic() + 4
                        while "+ read -r line" not in trace.read_text().partition("+ facts=()")[2]:
                            if proc.poll() is not None or time.monotonic() >= deadline:
                                self.fail("did not reach note input")
                            time.sleep(0.01)
                        self.helper("pause", sid)
                        before = self.snapshot()
                        self.assertIn("saving is paused", self.helper(*args, line=line))
                        self.assertEqual(before, self.snapshot())
                        reply, _ = proc.communicate(line + "\n", timeout=6)
                        self.assertEqual(proc.returncode, 0)
                    finally:
                        if proc.poll() is None:
                            proc.kill()
                # Both outcomes are observable. Never count a partial write as refusal.
                if "saving is paused" in reply:
                    self.assertEqual(before, self.snapshot())
                    self.assertNotIn("Saved:", reply)
                    print(host, "pending input refused")
                else:
                    self.assertIn("Saved:", reply)
                    for data in self.snapshot():
                        self.assertIn(line.encode(), data)
                    print(host, "pending input saved after pause")

    def test_guard_on_stdin_without_host_hook(self):
        # Synthetic fixture assembled at runtime. Never log the candidate.
        marker = "gh" + "p_" + "Qz79" * 9
        for host, key in (("codex", "session_id"), ("copilot", "sessionId")):
            with self.subTest(host=host):
                args = note_args(host, {key: "guard", "cwd": str(self.home)})
                clean = f"Use {host} column labels."
                self.helper(*args, line=clean)
                before = self.snapshot()
                self.assertTrue(all(clean.encode() in data for data in before))
                for extra, line in [
                    ((), marker),
                    (("--asked",), "Use purple labels.\n" + marker),
                    (("--replace", clean), marker),
                    (("--from", marker), "Use orange labels."),
                    (("--found", marker), "Use gray labels."),
                ]:
                    result = self.helper(*args, *extra, line=line)
                    self.assertTrue("A secret value is never saved" in result)
                    self.assertFalse(marker in result)
                    self.assertTrue(before == self.snapshot())
                self.helper("pause", host + "-guard")
                result = self.helper(*args, "--asked", line=marker)
                self.assertTrue("A secret value is never saved" in result)
                self.assertIn("saving is paused", self.helper(*args, line=clean))
                self.assertTrue(before == self.snapshot())
                self.assertFalse(any(marker.encode() in path.read_bytes()
                                     for path in self.home.rglob("*") if path.is_file()))

    def test_invalid_identity_stops_before_write(self):
        for fields in ({}, {"sessionId": ""}, {"session_id": "a.b"},
                       {"session_id": "one", "sessionId": "two"},
                       {"tool_input": {"session_id": "other"}}):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                note_args("copilot", dict(fields, cwd=str(self.home)))
        self.assertEqual((None, None), self.snapshot())


if __name__ == "__main__":
    unittest.main()
