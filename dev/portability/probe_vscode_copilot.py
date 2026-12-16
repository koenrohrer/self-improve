"""Offline VS Code Copilot harness contract. No editor, model or installation.
Run python3 dev/portability/probe_vscode_copilot.py. Never install these deny-only hooks.
https://code.visualstudio.com/docs/agent-customization/hooks
https://docs.github.com/en/copilot/reference/hooks-reference
"""
import hashlib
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


def startup(*, repo=False):
    home = Path.home()
    if not (home / "offline-fixture").is_file() or home / ".copilot" != Path(os.environ["COPILOT_HOME"]):
        raise RuntimeError("disposable profile required")

    def load():
        if repo:
            manifest = home / ".copilot/approved.json"
            return cli.frame(cli.repo_fixture(home, event["cwd"], manifest), repo=True)
        note = home / ".claude/rules/violetchartfixture.md"
        if note.is_symlink() or not note.is_file():
            return ""
        return cli.frame(note.read_text(encoding="utf-8"))

    try:
        event = json.load(sys.stdin, object_pairs_hook=guard.unique_fields)
        if (not isinstance(event, dict) or "sessionId" not in event
                # Existing history may already contain an older note (D8).
                or event.get("source") not in ("startup", "new")
                or any(k in event for k in ("toolName", "toolArgs", "hook_event_name"))
                or event.get("cwd") != str(Path.cwd())):
            return {}
        prompt_input("copilot", dict(event, prompt=""))
        return session_output("copilot", "sessionStart",
                              home / ".claude/self-improve/settings.md", load)
    except (ValueError, OSError, RecursionError, subprocess.TimeoutExpired, cli.Withheld):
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
        self.env = dict(GIT_CONFIG_NOSYSTEM="1", PATH=os.environ["PATH"], HOME=tmp.name, USERPROFILE=tmp.name,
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

    def invoke(self, name, *, directory=None, **fields):
        directory = directory or self.work
        handler, = self.hooks[name]
        event = dict(cwd=str(directory), timestamp=1, sessionId="sample")
        event.update(fields)

        def snapshot():
            return [p.read_bytes() if p.exists() else None for p in (self.note, self.log)]

        before = snapshot()
        reply = subprocess.run([handler["exec"], *handler["args"]], input=json.dumps(event),
                               cwd=directory, env=self.env, text=True, capture_output=True,
                               timeout=6, check=True)
        self.assertEqual(before, snapshot())
        self.assertEqual(reply.stderr, "")
        self.assertEqual(len(reply.stdout.splitlines()), 1)
        return json.loads(reply.stdout)

    def test_fresh_context_after_inverse_and_removal(self):
        self.settings.write_text("deliver_copilot: yes\n")
        args = ("note", "violetchartfixture", "--session", "copilot-writer")

        def fresh(sid, expected, absent):
            reply = self.invoke("sessionStart", source="new", sessionId=sid)
            self.assertEqual(reply, {"additionalContext": cli.frame(self.note.read_text())})
            self.assertIn(expected, reply["additionalContext"])
            self.assertNotIn(absent, reply["additionalContext"])

        self.helper(*args, line=cli.MARKER)
        original = self.note.read_bytes()
        fresh("first", cli.MARKER, cli.CORRECTED)
        self.helper(*args, "--replace", cli.MARKER, line=cli.CORRECTED)
        fresh("second", cli.CORRECTED, cli.MARKER)
        # Explicit inverse edit only. No inference about natural-language undo.
        self.helper(*args, "--replace", cli.CORRECTED, line=cli.MARKER)
        self.assertEqual(self.note.read_bytes(), original)
        fresh("third", cli.MARKER, cli.CORRECTED)
        self.helper(*args, "--remove", cli.MARKER, "--ok")
        self.assertFalse(self.note.exists())
        for value in (cli.MARKER, cli.CORRECTED):
            self.assertIn(value, self.log.read_text())
        for source in ("new", "resume"):
            self.assertEqual(self.invoke("sessionStart", source=source, sessionId="fourth"), {})

    def test_repo_isolation(self):
        # Only the launcher selects repository mode. Seed a personal note
        # so every empty result also checks for unwanted fallback.
        self.settings.write_text("deliver_copilot: yes\n")
        self.helper("note", "violetchartfixture", "--session", "sample", line=cli.MARKER)
        self.assertIn(cli.MARKER, self.invoke("sessionStart", source="new")["additionalContext"])
        self.hooks["sessionStart"][0]["args"][-1] = "--repo-startup"
        manifest = self.home / ".copilot/approved.json"
        a, b = self.home / "garden", self.home / "garden tools"
        approvals = {}

        def git(root, *args):
            subprocess.run(["git", *args], cwd=root, env=self.env, capture_output=True,
                           check=True, timeout=5)

        def note(root):
            return root / "CLAUDE.local.md"

        def approve(root):
            approvals[str(root)] = hashlib.sha256(note(root).read_bytes()).hexdigest()
            manifest.write_text(json.dumps(approvals))

        def check(directory, expected=None, source="new", **fields):
            before = [note(root).read_bytes() for root in (a, b)]
            reply = self.invoke("sessionStart", directory=directory, source=source, **fields)
            want = {} if expected is None else {
                "additionalContext": cli.frame(note(expected).read_text(), repo=True)}
            self.assertEqual(reply, want)
            self.assertEqual(before, [note(root).read_bytes() for root in (a, b)])

        for root, line in [(a, "Fixture roses use green labels."),
                           (b, "Fixture lilies use blue labels.")]:
            root.mkdir()
            git(root, "init", "-q")
            self.helper("note", "repo", "--dir", str(root), "--session", "sample", line=line)
            self.assertIn(line, note(root).read_text())
        check(a)
        approve(a)
        check(a, a)
        check(b)
        approve(b)
        check(b, b, "new")
        check(b, source="resume")
        check(a, cwd=str(b))
        check(self.work)
        sub = a / "src"
        sub.mkdir()
        check(sub, a, "startup")
        git(sub, "init", "-q")
        check(sub)
        self.settings.write_text("deliver_codex: yes\n")
        check(a)
        self.settings.write_text("deliver_copilot: yes\n")

        # Invalid or foreign approvals cannot authorize a local note.
        saved = manifest.read_bytes()
        foreign = self.home / "approved.json"
        foreign.write_bytes(saved)
        manifest.unlink()
        check(a)
        manifest.symlink_to(foreign)
        check(a)
        manifest.unlink()
        key = json.dumps(str(a))
        for bad in ("{", "[]", "null", f'{{{key}:"bad",{key}:"{approvals[str(a)]}"}}'):
            manifest.write_text(bad)
            check(a)
        manifest.write_bytes(saved)
        check(a, a)

        original = note(a).read_bytes()
        note(a).write_bytes(note(b).read_bytes())
        check(a, source="new")
        check(a, source="resume")
        check(b, b)
        note(a).unlink()
        note(a).symlink_to(note(b))
        approve(a)
        check(a)
        note(a).unlink()
        note(a).write_text("x" * cli.LIMIT)
        approve(a)
        check(a)
        note(a).write_bytes(original)
        approve(a)
        check(a, a)
        (a / ".gitignore").write_text("!CLAUDE.local.md\n")
        check(a)
        (a / ".gitignore").unlink()
        check(a, a)
        git(a, "add", "-f", "--", note(a).name)
        check(a)
        check(b, b, "new")
        check(b, source="resume")

    def test_linked_worktrees(self):
        self.settings.write_text("deliver_copilot: yes\n")
        self.hooks["sessionStart"][0]["args"][-1] = "--repo-startup"
        manifest = self.home / ".copilot/approved.json"
        base, linked = self.work, self.home / "linked project"

        def git(*args):
            subprocess.run(["git", *args], cwd=base, env=self.env, capture_output=True,
                           check=True, timeout=6)

        git("init", "-q")
        git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
            "commit", "--allow-empty", "-qm", "Synthetic root")
        git("worktree", "add", "-q", "--detach", str(linked), "HEAD")
        approvals = {}
        expected = {}
        for root, line in [(base, "Fixture base uses amber."),
                           (linked, "Fixture linked uses red.")]:
            self.helper("note", "repo", "--dir", str(root), "--session", "sample", line=line)
            note = root / "CLAUDE.local.md"
            self.assertIn(line, note.read_text())
            approvals[str(root)] = hashlib.sha256(note.read_bytes()).hexdigest()
            expected[root] = {"additionalContext": cli.frame(note.read_text(), repo=True)}

        # Switch roots using the same synthetic session ID. Shared Git
        # metadata must not extend approval to the other checkout.
        for allowed in [(base,), (linked,), (base, linked), ()]:
            manifest.write_text(json.dumps({str(r): approvals[str(r)] for r in allowed}))
            for root in (base, linked):
                self.assertEqual(self.invoke("sessionStart", directory=root, source="resume"), {})
                reply = self.invoke("sessionStart", directory=root, source="new")
                self.assertEqual(reply, expected[root] if root in allowed else {})
                data = (root / "CLAUDE.local.md").read_bytes()
                self.assertEqual(hashlib.sha256(data).hexdigest(), approvals[str(root)])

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
        self.assertEqual(self.invoke("sessionStart", source="resume", sessionId="other"), {})
        fresh_reply = self.invoke("sessionStart", source="new", sessionId="other")
        self.assertEqual(fresh_reply, {"additionalContext": cli.frame(self.note.read_text())})
        self.assertIn(cli.CORRECTED, fresh_reply["additionalContext"])
        self.assertNotIn(cli.MARKER, fresh_reply["additionalContext"])
        self.settings.write_text("deliver_copilot: no\n")
        self.assertEqual(self.invoke("sessionStart", source="new"), {})
        self.assertEqual(self.invoke("sessionStart", source="resume"), {})
        self.settings.write_text("deliver_copilot: yes\n")
        self.note.write_text("x" * cli.LIMIT)
        self.assertEqual(self.invoke("sessionStart", source="startup"), {})

    def test_direct_writes(self):
        # Synthetic payloads only. The harness never dispatches a file operation.
        self.helper("note", "violetchartfixture", "--session", "copilot-sample", line=cli.MARKER)
        target = self.work / "CLAUDE.local.md"
        tools = {
            "create": {"path": str(target), "file_text": cli.CORRECTED},
            "edit": {"path": str(self.note), "old_str": cli.MARKER, "new_str": cli.CORRECTED},
            "str_replace_editor": {"path": str(self.note), "command": "str_replace"},
            "apply_patch": {"input": "synthetic patch for CLAUDE.local.md"},
        }

        def check(tool, args, sid, reason):
            reply = self.invoke("preToolUse", toolName=tool, toolArgs=args, sessionId=sid)
            self.assertEqual(reply, {"permissionDecision": "deny", "permissionDecisionReason": reason})
            self.assertFalse(target.exists())

        self.helper("pause", "copilot-sample")
        for tool, fields in tools.items():
            with self.subTest(tool=tool):
                payload = dict(fields, sessionId="other", asked=True)
                for args in (payload, json.dumps(payload)):
                    check(tool, args, "sample", guard.REASON)
                    check(tool, args, "other", guard.CONTROL)
                    check(tool, args, "", guard.INVALID)
        check("unknown", {}, "sample", guard.INVALID)
        for key in ("tool_name", "tool_input"):
            reply = self.invoke("preToolUse", toolName="edit", toolArgs={}, **{key: "other"})
            self.assertEqual(reply, {"permissionDecision": "deny",
                                     "permissionDecisionReason": guard.INVALID})
        self.helper("resume", "copilot-sample")
        for tool, fields in tools.items():
            check(tool, fields, "sample", guard.CONTROL)
        self.assertFalse((self.home / "shape").exists())

    def test_repeated_calls(self):
        # Replay identical inputs after state changes. Neither arguments nor
        # the previous decision establish the acting session's current state.
        cases = [("bash", json.dumps({"command": "printf fixture"})),
                 ("apply_patch", {"patch": "synthetic fixture"})]
        for action, sid, paused in [(None, None, set()),
                                    ("pause", "sample", {"sample"}),
                                    ("pause", "peer", {"sample", "peer"}),
                                    ("resume", "sample", {"peer"}),
                                    ("resume", "peer", set())]:
            if action:
                self.assertIn("Saving " + action + "d", self.helper(action, "copilot-" + sid))
            for actor in ("sample", "peer"):
                reason = guard.REASON if actor in paused else guard.CONTROL
                for tool, args in cases:
                    with self.subTest(action=action, sid=sid, actor=actor, tool=tool):
                        reply = self.invoke("preToolUse", sessionId=actor, toolName=tool, toolArgs=args)
                        self.assertEqual(reply, {"permissionDecision": "deny",
                                                 "permissionDecisionReason": reason})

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
    if sys.argv[1:] in (["--startup"], ["--repo-startup"]):
        print(json.dumps(startup(repo=sys.argv[1] == "--repo-startup")))
    else:
        unittest.main()
