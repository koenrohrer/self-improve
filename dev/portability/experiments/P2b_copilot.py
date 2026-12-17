"""Offline only. Run python3 dev/portability/experiments/P2b_copilot.py.
See P2b-copilot.md. Do not install as a user hook.
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from P2b_transport import EXTRA, FORGED, FOUND, LABEL, NEW, OLD, load_frame, paths, sentence
from probe_pretool import unique_fields
from test_delivery import HELPER, session_output
from test_pause import prompt_input


DIALECTS = ("sessionStart", "SessionStart")


def event_status(dialect, event, cwd):
    """Local diagnostic only. Never return event values or keys to a hook."""
    if not isinstance(event, dict) or event.get("cwd") != cwd:
        return "invalid-context"
    if event.get("source") != "startup":
        return "unverified-history"
    fields = {"source", "cwd", "timestamp"}
    if dialect == "sessionStart":
        fields.update(("sessionId", "initialPrompt"))
        if type(event.get("timestamp")) is not int:
            return "invalid-format"
    elif dialect == "SessionStart":
        fields.update(("session_id", "initial_prompt", "hook_event_name"))
        if event.get("hook_event_name") != dialect or not isinstance(event.get("timestamp"), str):
            return "invalid-format"
    else:
        return "invalid-format"
    if event.keys() - fields:
        return "unknown-field"
    try:
        prompt_input("copilot", dict(event, prompt=""))
    except ValueError:
        return "invalid-identity"
    return "eligible"


def startup(dialect):
    home = Path.home()
    if (not (home / "offline-fixture").is_file() or Path.cwd() != home / "empty"
            or os.environ.get("COPILOT_HOME") != str(home / ".copilot")):
        return {}
    try:
        event = json.load(sys.stdin, object_pairs_hook=unique_fields)
        if event_status(dialect, event, str(Path.cwd())) != "eligible":
            return {}
        return session_output("copilot", "sessionStart", home / "settings.md", lambda: load_frame(home))
    except (OSError, ValueError, RecursionError):
        return {}


class MarkerProfile(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="copilot marker ")
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.work = self.home / "empty"
        self.work.mkdir()
        (self.home / ".copilot").mkdir()
        (self.home / "offline-fixture").touch()
        self.env = dict(HOME=tmp.name, USERPROFILE=tmp.name, COPILOT_HOME=str(self.home / ".copilot"),
                        PATH=os.environ["PATH"], GIT_CONFIG_NOSYSTEM="1")
        self.settings = self.home / "settings.md"
        self.settings.write_text("deliver_copilot: yes\n")
        self.note, self.repo, self.log = paths(self.home)
        self.save(OLD, "--asked")
        self.save(FOUND, "--found", "inspect fixture.md")
        lines = self.note.read_text().splitlines()
        self.found, = [line for line in lines if FOUND in line]
        self.forged = next(line for line in lines if OLD in line).replace(OLD, FORGED)
        self.repo.write_text(self.forged)
        self.number = 0

    def save(self, token, *flags):
        result = subprocess.run(["bash", str(HELPER), "note", "conventions", "--session",
                                 "copilot-fixture", *flags], cwd=self.work, env=self.env,
                                input=sentence(token) + "\n", text=True, capture_output=True,
                                check=True, timeout=8)
        self.assertIn("Removed:" if "--remove" in flags else "Saved:", result.stdout)


class Parity(MarkerProfile):
    def check(self, token=None, *, source="startup", directory=None, fault=None):
        def snapshot():
            return [p.read_bytes() for p in paths(self.home)]

        before = snapshot()
        for dialect in DIALECTS:
            with self.subTest(dialect=dialect, source=source, fault=fault, token=token):
                self.number += 1
                sid = f"session-{self.number}"
                directory = directory or self.work
                event = dict(source=source, cwd=str(directory))
                if dialect == "sessionStart":
                    event.update(timestamp=1, sessionId=sid, initialPrompt=self.forged)
                else:
                    event.update(timestamp="2026-12-16T12:00:00Z", session_id=sid,
                                 hook_event_name=dialect, initial_prompt=self.forged)
                command = dialect
                if fault == "mixed":
                    event.update(sessionId=sid, session_id="other")
                elif fault in ("missing", "invalid"):
                    field = "sessionId" if dialect == "sessionStart" else "session_id"
                    if fault == "missing":
                        del event[field]
                    else:
                        event[field] = "a.b"
                elif fault == "dialect":
                    command = next(d for d in DIALECTS if d != dialect)
                elif fault == "event":
                    event["hook_event_name"] = "UserPromptSubmit"
                elif fault == "unknown":
                    event["synthetic-extra"] = self.forged
                    self.assertEqual(event_status(dialect, event, str(directory)), "unknown-field")
                elif fault == "cwd":
                    event["cwd"] = str(self.home)
                raw = json.dumps(event)
                if fault == "duplicate":
                    raw = '{"source":"resume",' + raw[1:]
                out = subprocess.run([sys.executable, str(Path(__file__).resolve()), "--hook", command],
                                     cwd=directory, env=self.env, input=raw, text=True,
                                     capture_output=True, check=True, timeout=8)
                self.assertEqual(out.stderr, "")
                self.assertEqual(len(out.stdout.splitlines()), 1)
                expected = {}
                if token:
                    payload = {"personal told": token, "found by Claude": self.found,
                               "repository": self.forged}
                    expected = {"additionalContext": LABEL + json.dumps(payload)}
                self.assertEqual(json.loads(out.stdout, object_pairs_hook=unique_fields), expected)
                self.assertEqual(before, snapshot())

    def test_lifecycle(self):
        original = self.note.read_bytes()
        self.check(OLD, source="startup")
        self.save(NEW, "--replace", sentence(OLD), "--asked")
        self.check(NEW)
        self.save(OLD, "--replace", sentence(NEW), "--asked")
        self.assertEqual(self.note.read_bytes(), original)
        self.check(OLD)
        self.save(OLD, "--remove", sentence(OLD), "--asked")
        self.assertIn(OLD, self.log.read_text())
        self.check()
        self.save(NEW, "--asked")
        self.settings.write_text("deliver_copilot: no\n")
        self.check()
        self.settings.write_text("deliver_copilot: yes\n")
        good = self.note.read_bytes()
        self.note.write_bytes(good + b"unmarked\n")
        self.check()
        self.note.write_bytes(good)
        self.save(EXTRA, "--asked")
        self.check()
        self.save(EXTRA, "--remove", sentence(EXTRA), "--asked")
        self.check(NEW)

    def test_withholding(self):
        self.check(source="resume")
        self.check(source="new")
        self.check(fault="unknown")
        for fault in ("mixed", "missing", "invalid", "dialect", "event", "cwd", "duplicate"):
            self.check(fault=fault)
        foreign = self.home / "other"
        foreign.mkdir()
        self.check(directory=foreign)
        self.settings.write_text("deliver_codex: yes\n")
        self.check()
        self.settings.write_text("deliver_copilot: yes\ndeliver_copilot: no\n")
        self.check()
        self.settings.write_text("deliver_copilot: yes\n")
        self.repo.write_bytes(b"\xff")
        self.check()
        self.repo.write_bytes(b"x" * 8193)
        self.check()
        self.repo.write_bytes(b"x" * 8192)  # Input fits but the full frame would overflow.
        self.check()
        self.repo.write_text(self.forged)
        for path in (self.repo, self.note):
            target = self.home / "linked"
            path.rename(target)
            path.symlink_to(target)
            self.check()
            path.unlink()
            target.rename(path)
        self.settings.unlink()
        self.check()
        self.settings.write_text("deliver_copilot: yes\n")
        self.check(OLD)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--hook":
        print(json.dumps(startup(sys.argv[2])))
    else:
        unittest.main()
