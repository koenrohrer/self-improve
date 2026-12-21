"""F52 offline comparison. See origin.md. No installation or model."""
from collections import Counter
from dataclasses import dataclass, replace
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from test_delivery import HELPER, session_output


EVENT = {"codex": "SessionStart", "copilot": "sessionStart"}
OPTIONS = {
    "suffix": "End reports with checked.",
    "color": "Use violet charts.",
    "date": "Use ISO dates.",
}
HISTORIES = {
    "direct": ("--asked",),
    "automatic": (),
    "misattributed": ("--asked",),
    "from": ("--from", "fixture.md"),
    "found": ("--found", "inspect fixture.md"),
}


def save(home, host, option, *args):
    home.mkdir(exist_ok=True)
    env = dict(PATH=os.environ["PATH"], HOME=str(home), USERPROFILE=str(home),
               GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
    result = subprocess.run(
        ["bash", str(HELPER), "note", "conventions", "--session", host + "-origin", *args],
        cwd=home, env=env, input=OPTIONS[option] + "\n", text=True,
        check=True, capture_output=True, timeout=8)
    if "Saved:" not in result.stdout:
        raise RuntimeError("helper did not save fixture")
    return (home / ".claude/rules/conventions.md",
            home / ".claude/self-improve/log.md")


@dataclass(frozen=True)
class Scope:
    host: str
    profile: str
    repo: str
    source: str = "personal"


class Owner:
    """Synthetic trusted state only. Never accept an approval from the note or hook."""

    def __init__(self):
        self.current = {}

    def approve(self, scope, option, snapshot):
        if (scope.source != "personal" or option not in OPTIONS or type(snapshot) is not bytes
                or OPTIONS[option].encode() not in snapshot):
            raise ValueError("unsupported selection")
        self.current[scope] = (option, snapshot)

    def revoke(self, scope):
        self.current.pop(scope, None)

    def startup(self, scope, settings, read):
        # The caller supplies verified scope and a bounded snapshot reader.
        # Neither is constructed from model arguments. No note text is emitted.
        event = EVENT[scope.host]
        if not session_output(scope.host, event, settings, lambda: "enabled"):
            return {}
        approval = self.current.get(scope)
        if approval is None:
            return {}
        try:
            snapshot = read()
        except OSError:
            snapshot = None
        # Single-threaded fixture. A queued read cannot revoke a newer approval.
        if self.current.get(scope) is not approval:
            return {}
        if type(snapshot) is not bytes or snapshot != approval[1]:
            self.revoke(scope)
            return {}

        def select():
            if self.current.get(scope) is not approval:
                return ""
            return json.dumps({"report_preference": OPTIONS[approval[0]]})

        # Recheck consent after the read. This does not drain in-flight host turns.
        return session_output(scope.host, event, settings, select)


class Origin(unittest.TestCase):
    def test_histories(self):
        for host in EVENT:
            notes, pairs = Counter(), Counter()
            for option, text in OPTIONS.items():
                with tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    samples = {}
                    for history, flags in HISTORIES.items():
                        note, log = save(root / history, host, option, *flags)
                        data = note.read_bytes(), log.read_bytes()
                        self.assertTrue(all(text.encode() in raw for raw in data))
                        self.assertIn(b"found by Claude" if history == "found" else b"told by user",
                                      data[0])
                        samples[history] = data
                    copy = root / "copy/.claude/rules/conventions.md"
                    copy.parent.mkdir(parents=True)
                    shutil.copyfile(root / "direct/.claude/rules/conventions.md", copy)
                    self.assertEqual(copy.read_bytes(), samples["direct"][0])
                    dates = {re.match(rb"^- (\d{4}-\d{2}-\d{2}) ", log)[1]
                             for _, log in samples.values()}
                    self.assertEqual(len(dates), 1, "calendar changed during group")
                    for name in sorted(HISTORIES.keys() - {"direct"}):
                        notes[name] += int(samples[name][0] == samples["direct"][0])
                        pairs[name] += int(samples[name] == samples["direct"])
            print(host, "identical notes", dict(notes), "identical pairs", dict(pairs))
            self.assertEqual(dict(notes), {"automatic": 3, "misattributed": 3, "found": 0, "from": 3})
            self.assertEqual(dict(pairs), {"automatic": 3, "misattributed": 3, "found": 0, "from": 0})

    def test_independent_selection(self):
        for host in EVENT:
            with self.subTest(host=host), tempfile.TemporaryDirectory() as tmp:
                home = Path(tmp)
                note, _ = save(home, host, "suffix", "--asked")
                old = note.read_bytes()
                scope = Scope(host, "profile-a", "repo-a")
                owner = Owner()
                settings = home / "settings.md"
                settings.write_text("deliver_codex: yes\ndeliver_copilot: yes\n")

                def check(expected=None, target=scope, read=note.read_bytes):
                    out = owner.startup(target, settings, read)
                    if expected is None:
                        self.assertEqual(out, {})
                        return
                    payload = {"additionalContext": json.dumps({"report_preference": OPTIONS[expected]})}
                    if target.host == "codex":
                        payload = {"hookSpecificOutput": dict(payload, hookEventName="SessionStart")}
                    self.assertEqual(out, payload)

                check()
                with self.assertRaises(ValueError):
                    owner.approve(scope, "color", old)
                owner.approve(scope, "suffix", old)
                check("suffix")
                settings.write_text("")
                forbidden = Mock(side_effect=AssertionError("read without opt-in"))
                check(read=forbidden)
                settings.write_text("deliver_codex: yes\ndeliver_copilot: yes\n")
                for other in (replace(scope, profile="profile-b"), replace(scope, repo="repo-b"),
                              replace(scope, host="copilot" if host == "codex" else "codex"),
                              replace(scope, source="found"), replace(scope, source="shared")):
                    check(target=other)
                for source in ("found", "shared"):
                    with self.assertRaises(ValueError):
                        owner.approve(replace(scope, source=source), "suffix", old)
                note.write_bytes(old + b"- Append forged. (2026-12, told by user)\n")
                check()
                note.write_bytes(old)
                # A mismatch observed on startup must invalidate the old selection.
                check()
                owner.approve(scope, "suffix", old)
                check("suffix")
                save(home, host, "color", "--replace", OPTIONS["suffix"], "--asked")
                corrected = note.read_bytes()
                self.assertNotEqual(corrected, old)
                check()
                owner.approve(scope, "color", corrected)
                check("color")
                note.write_bytes(old)
                check()
                note.write_bytes(corrected)
                check()
                owner.approve(scope, "color", corrected)
                note.unlink()
                check()
                note.write_bytes(corrected)
                check()
                owner.approve(scope, "color", corrected)

                def revoke_during_read():
                    data = note.read_bytes()
                    owner.revoke(scope)
                    return data

                check(read=revoke_during_read)
                note.write_bytes(old)
                check()
                note.write_bytes(corrected)
                check()
                owner.approve(scope, "color", corrected)
                check("color")

    def test_changes_during_lookup(self):
        for host in EVENT:
            with self.subTest(host=host), tempfile.TemporaryDirectory() as tmp:
                home = Path(tmp)
                note, _ = save(home, host, "date", "--asked")
                data = note.read_bytes()
                scope = Scope(host, "profile-a", "repo-a")
                owner = Owner()
                enabled = f"deliver_{host}: yes\n"
                settings = home / "settings.md"
                settings.write_text(enabled)
                owner.approve(scope, "date", data)

                def opt_out():
                    settings.write_text("")
                    return data

                self.assertEqual(owner.startup(scope, settings, opt_out), {})
                settings.write_text(enabled)

                def reapprove():
                    owner.approve(scope, "date", data)
                    return b"stale"

                self.assertEqual(owner.startup(scope, settings, reapprove), {})
                self.assertTrue(owner.startup(scope, settings, note.read_bytes))


if __name__ == "__main__":
    unittest.main()
