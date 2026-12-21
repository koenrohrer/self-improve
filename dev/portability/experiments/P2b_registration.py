"""Offline POSIX rehearsal only. No host discovery. See P2b-registration.md."""
from copy import deepcopy
import json
from pathlib import Path
import shlex
import subprocess
import sys
import unittest

import P2b_copilot as fixture


def config(script, event, form):
    args = [str(script), "--hook", event]
    if form == "exec":
        handler = dict(type="command", exec=sys.executable, args=args)
    elif form == "command":
        handler = dict(type="command", command=shlex.join([sys.executable, *args]))
    else:
        raise ValueError("unknown fixture form")
    return {"version": 1, "hooks": {event: [handler]}}


def load(directory, script, event, form):
    # Only execute the exact disposable fixture. Do not emulate host discovery.
    path = directory / "preference.json"
    if path.is_symlink() or list(directory.glob("*.json")) != [path]:
        raise ValueError("expected exactly one registration")
    data = json.loads(path.read_text("utf-8"), object_pairs_hook=fixture.unique_fields)
    if (not isinstance(data, dict) or type(data.get("version")) is not int
            or data != config(script, event, form)):
        raise ValueError("unexpected fixture configuration")
    name, = data["hooks"]
    handler, = data["hooks"][name]
    if "exec" in handler:
        return name, [handler["exec"], *handler["args"]]
    return name, ["bash", "-c", handler["command"]]


def payload(event, cwd, source, number):
    sid = f"fixture-{number}"
    if event == "sessionStart":
        return dict(cwd=str(cwd), source=source, timestamp=1, sessionId=sid)
    return dict(cwd=str(cwd), source=source, timestamp="2026-12-16T12:00:00Z",
                session_id=sid, hook_event_name="SessionStart")


class Registration(fixture.MarkerProfile):
    def setUp(self):
        super().setUp()
        self.directory = Path(self.env["COPILOT_HOME"]) / "hooks"
        self.directory.mkdir()
        self.script = self.directory / "reader's startup hook.py"
        self.script.symlink_to(Path(fixture.__file__).resolve())
        self.path = self.directory / "preference.json"

    def install(self, event, form):
        self.event, self.form = event, form
        self.path.write_text(json.dumps(config(self.script, event, form)), encoding="utf-8")

    def invoke(self, expected=None, *, source="startup", mismatch=False, cwd=None):
        def snapshot():
            return [p.read_bytes() for p in fixture.paths(self.home)] + [self.path.read_bytes()]

        before = snapshot()
        name, argv = load(self.directory, self.script, self.event, self.form)
        if mismatch:
            name = next(e for e in fixture.DIALECTS if e != name)
        self.number += 1
        cwd = cwd or self.work
        event = payload(name, cwd, source, self.number)
        reply = subprocess.run(argv, input=json.dumps(event), cwd=cwd, env=self.env,
                               text=True, capture_output=True, timeout=8, check=True)
        self.assertEqual(snapshot(), before)
        self.assertEqual(reply.stderr, "")
        self.assertEqual(len(reply.stdout.splitlines()), 1)
        output = {}
        if expected:
            fields = {"personal told": expected, "found by Claude": self.found,
                      "repository": self.forged}
            output = {"additionalContext": fixture.LABEL + json.dumps(fields)}
        self.assertEqual(json.loads(reply.stdout, object_pairs_hook=fixture.unique_fields), output)

    def lifecycle(self, event, form):
        self.install(event, form)
        self.invoke(fixture.OLD, source="startup")
        self.invoke(source="resume")
        self.invoke(mismatch=True)
        self.invoke(cwd=self.home)
        self.settings.write_text("deliver_copilot: no\n")
        self.invoke()
        self.settings.write_text("deliver_copilot: yes\n")
        original = self.note.read_bytes()
        self.save(fixture.NEW, "--replace", fixture.sentence(fixture.OLD), "--asked")
        self.invoke(fixture.NEW)
        self.save(fixture.OLD, "--replace", fixture.sentence(fixture.NEW), "--asked")
        self.assertEqual(self.note.read_bytes(), original)
        self.invoke(fixture.OLD)
        self.save(fixture.OLD, "--remove", fixture.sentence(fixture.OLD), "--asked")
        self.invoke()

    def test_exec_camel(self):
        self.lifecycle("sessionStart", "exec")

    def test_exec_compatible(self):
        self.lifecycle("SessionStart", "exec")

    def test_command_camel(self):
        self.lifecycle("sessionStart", "command")

    def test_command_compatible(self):
        self.lifecycle("SessionStart", "command")

    def test_registration_drift(self):
        event, form = "sessionStart", "exec"
        self.install(event, form)
        original = json.loads(self.path.read_text())

        def reject():
            with self.assertRaises(ValueError):
                load(self.directory, self.script, event, form)

        extra = self.directory / "duplicate.json"
        extra.write_bytes(self.path.read_bytes())
        reject()
        extra.unlink()
        for change in ("duplicate", "alias", "prompt", "mixed", "args", "version"):
            with self.subTest(change=change):
                data = deepcopy(original)
                hooks = data["hooks"]
                entry = hooks[event][0]
                if change == "duplicate":
                    hooks[event].append(entry)
                elif change == "alias":
                    hooks["SessionStart"] = [entry]
                elif change == "prompt":
                    hooks["userPromptSubmitted"] = [entry]
                elif change == "mixed":
                    entry["command"] = "unexpected"
                elif change == "args":
                    entry["args"][-1] = "SessionStart"
                else:
                    data["version"] = True
                self.path.write_text(json.dumps(data))
                reject()
        self.path.write_text('{"version":1,' + json.dumps(original)[1:])
        reject()


if __name__ == "__main__":
    unittest.main()
