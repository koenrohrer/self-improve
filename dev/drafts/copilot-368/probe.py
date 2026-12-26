#!/usr/bin/env python3
"""Experiment 368, the hooks for VS Code's Copilot on Windows with inputs and days that dev/test_copilot_windows.py does not have. On GitHub's Windows machine:
  python probe.py [5.1|7]      one JSON line per case. Nothing here is judged: it shows what happens. All keys are fake, the home folder is made up."""
import json, os, subprocess, sys, tempfile, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2])); sys.argv, SH = sys.argv[:1], sys.argv[1]
import test_copilot_windows as co
from test_windows import HEAD, SHELLS
KEY, M = co.KEY, co.MONTH
def say(case, **k): print(json.dumps({"shell": SH, "case": case, **k}, ensure_ascii=False)[:1500], flush=True)
def world():
    t = Path(tempfile.mkdtemp(prefix="p3 ")).resolve(); home = t / "h"; proj = t / "p"; (home / ".claude/rules").mkdir(parents=True); (home / ".claude/self-improve").mkdir(); proj.mkdir()
    (home / ".claude/self-improve/settings.md").write_bytes(b"mode: auto\n"); (home / ".claude/rules/a.md").write_bytes((HEAD + f"# A\n- MARK_A {M}\n").encode()); (home / ".claude/rules/b.md").write_bytes((HEAD + f"# B\n- MARK_B {M}\n").encode())
    return home, proj, co.env_for(home, co.PLUGIN)
def start(home, proj, env, data=None):
    rc, out, err, s = co.hook(SH, co.START, data or {**co.base(proj), "source": "new"}, env); c = co.context(out)
    return {"rc": rc, "rules": "# Self-improvement rules" in c, "a": c.count("MARK_A"), "b": c.count("MARK_B"), "says_scripts_blocked": "does not let the scripts" in c, "len": len(c), "s": round(s, 1), "err": err[:300], "out": out[:200] if not c else ""}
def guard(env, d):
    r = co.hook(SH, co.GUARD, d, env); return {"denied": co.denied(r), "s": round(r[3], 1), "why": r[1][:230], "err": r[2][:200]}
def held(f, sec):      # another program has the file open and shares it with nobody, as some editors and scanners do
    p = subprocess.Popen([SHELLS["7"], "-nop", "-c", f"$f=[IO.File]::Open('{f}','Open','ReadWrite','None'); 'open'; Start-Sleep {sec}; $f.Close()"], stdout=subprocess.PIPE, text=True); p.stdout.readline(); return p

home, proj, env = world(); R = home / ".claude/rules"
say("plain start", **start(home, proj, env))
for name, f in (("a notes file held by another program", R / "a.md"), ("settings.md held", home / ".claude/self-improve/settings.md")): p = held(f, 15); say(name, **start(home, proj, env)); p.kill(); p.wait()
(R / "c.md").write_bytes(HEAD.encode() + b"# C\n- Z\xfcrich MARK_C (2026-12, told by user)\n"); say("a notes file in the old Windows code page", **start(home, proj, env)); (R / "c.md").unlink()
for name, cwd in (("no folder", ""), ("a folder that is gone", "Q:\\gone\\x"), ("a network folder", "\\\\localhost\\none\\x"), ("a remote address", "vscode-remote://wsl/home/x")): say("start, cwd: " + name, **start(home, proj, env, {"sessionId": "s-2", "timestamp": 1, "cwd": cwd, "source": "new"}))
say("start, no cwd at all", **start(home, proj, env, {"sessionId": "s-2", "source": "new"}))
seven = subprocess.run([SHELLS["7"], "-nop", "-c", "$env:PSModulePath"], capture_output=True, text=True).stdout.strip(); e7 = {**env, "PSModulePath": seven}
say("VS Code started from a PowerShell 7 window: start", **start(home, proj, e7)); say("VS Code started from a PowerShell 7 window: a key", **guard(e7, co.call("create", {"path": str(R / "x.md"), "file_text": KEY}, proj)))
for n in (1500, 6000):
    for i in range(n // 100): (R / f"t{i}.md").write_bytes((HEAD + "# T\n" + "".join(f"- topic {i} fact {j} about the build server, the release steps and who to ask, long enough to be a real one {M}\n" for j in range(100))).encode())
    say(f"start with {n} notes", **start(home, proj, env))
for f in R.glob("t*.md"): f.unlink()
note = str(R / "x.md")
cases = {
  "the tool local_shell": co.call("local_shell", {"command": f"'{KEY}' > '{note}'"}, proj),
  "git_apply_patch": co.call("git_apply_patch", {"patch": f"*** Begin Patch\n*** Add File: {note}\n+{KEY}\n*** End Patch"}, proj),
  "patch, two blanks in the header": co.call("apply_patch", f"*** Begin Patch\n***  Add File: {note}\n+{KEY}\n*** End Patch", proj),
  "patch, a blank before the header": co.call("apply_patch", f"*** Begin Patch\n *** Add File: {note}\n+{KEY}\n*** End Patch", proj),
  "patch, no blank after the colon": co.call("apply_patch", f"*** Begin Patch\n*** Add File:{note}\n+{KEY}\n*** End Patch", proj),
  "patch, Windows line ends": co.call("apply_patch", f"*** Begin Patch\r\n*** Add File: {note}\r\n+{KEY}\r\n*** End Patch\r\n", proj),
  "patch, new lines without a plus": co.call("apply_patch", f"*** Begin Patch\n*** Add File: {note}\n{KEY}\n*** End Patch", proj),
  "patch, a key moved into the notes": co.call("apply_patch", f"*** Begin Patch\n*** Update File: old.md\n*** Move to: {note}\n@@\n {KEY}\n-a\n+b\n*** End Patch", proj),
  "patch, a key in the project and a clean note": co.call("apply_patch", f"*** Begin Patch\n*** Add File: test.env\n+{KEY}\n*** Add File: {note}\n+- a fact\n*** End Patch", proj),
  "insert": co.call("insert", {"path": note, "insert_line": 1, "new_str": KEY}, proj),
  "first cd in one call, then a short name in the next": co.call("powershell", {"command": f"'{KEY}' > rules\\x.md"}, proj),
  "the short name of the folder": co.call("create", {"path": note.replace(".claude", "CLAUDE~1"), "file_text": KEY}, proj),
  "Local: run_in_terminal": {"hook_event_name": "PreToolUse", "session_id": "s", "tool_name": "run_in_terminal", "tool_input": {"command": f"'{KEY}' > '{note}'", "explanation": "x"}},
  "Local: create_and_run_task": {"hook_event_name": "PreToolUse", "session_id": "s", "tool_name": "create_and_run_task", "tool_input": {"task": {"label": "x", "type": "shell", "command": f"'{KEY}' > '{note}'"}}},
  "Local: apply_patch": {"hook_event_name": "PreToolUse", "session_id": "s", "tool_name": "apply_patch", "tool_input": {"input": f"*** Begin Patch\n*** Add File: {note}\n+{KEY}\n*** End Patch", "explanation": "x"}},
  "a project file of 2.2 MB that names the folder": co.call("create", {"path": str(proj / "big.md"), "file_text": "see ~/.claude/rules/a.md\n" + "a plain line of text\n" * 105000}, proj),
}
for name, d in cases.items(): say("guard: " + name, matcher=bool(__import__("re").fullmatch(co.GUARD["matcher"], d.get("toolName", "create"))), **guard(env, d))
conf = home / "work-claude"; (conf / "rules").mkdir(parents=True); (conf / "rules/a.md").write_bytes((HEAD + f"# A\n- MARK_A {M}\n").encode()); ec = {**env, "CLAUDE_CONFIG_DIR": str(conf)}
say("CLAUDE_CONFIG_DIR: start", **start(home, proj, ec)); say("CLAUDE_CONFIG_DIR: a key", **guard(ec, co.call("create", {"path": str(conf / "rules/x.md"), "file_text": KEY}, proj)))
old = {"hook_event_name": "SessionStart", "session_id": "s", "source": "new"}; rc, out, err, s = co.hook(SH, co.START, old, ec); say("CLAUDE_CONFIG_DIR, Local: start", rules="# Self-improvement rules" in out, a=out.count("MARK_A"), err=err[:200])
