---
name: doctor
description: >
  This skill should be used when the user asks to "check self-improve", "is self-improve
  working", "why is self-improve not saving anything", says they just installed or updated
  the self-improve plugin, or runs /self-improve:doctor. It verifies the install on this
  machine (session rules, hooks, folders, notes page, settings, git ignore, secret guard)
  and reports a short pass/fail list.
metadata:
  version: "0.2.145"
---

# Doctor

Verify that the self-improve plugin works on this machine and report a short pass/fail list. Without the user's OK, write only these: the two folders in check 2, the notes page in check 3 and the test file in check 6. Everything else is read-only.

On Windows, `~/.claude` is `%USERPROFILE%\.claude`. The plugin folder is `${CLAUDE_PLUGIN_ROOT}`; if that still reads as a placeholder, it is two levels above this skill's folder.

If the context says "Claude Code's folder here is ...", `CLAUDE_CONFIG_DIR` is set: use that folder wherever a check below says `~/.claude`, and name it in the report. Then also run `bash "<plugin folder>/hooks/si.sh" old-notes` and add one INFO line with what it prints: notes that an earlier version saved in `~/.claude`, where Claude Code does not look now. Copy them (`old-notes copy`) only after the user's OK; `old-notes leave` stops the question. The originals stay where they are.

**In Copilot** the nine checks do not apply; do this instead. Look in this chat's context for the line that starts "self-improve: this is Copilot on Windows". If it is there, run the `history` command it describes, and `secret-guard.ps1 --self-test` from the same folder, and say in one line each whether they work. If it is not there, say in one line: "The plugin's hooks do not run in this chat, so no notes are loaded and nothing checks for secrets. A rule of your company can be the reason: `Chat: Open Customizations`, Hooks, shows it as Won't run." Then point to https://github.com/koenrohrer/self-improve/blob/main/docs/copilot-windows.md. Never suggest a way around a company's rule. On a Mac or Linux the plugin does nothing in Copilot yet: say that.

## Checks

Run all nine, in order, even when one fails.

1. **Session rules.** Look in this session's context for the heading "Self-improvement rules (from the self-improve plugin)". Judge from context only; reading the file from disk proves nothing. PASS if it is there. If it is there only because `~/.claude/CLAUDE.md` contains it, PASS and say "via CLAUDE.md". If it appears twice, say so and offer to remove the copy from `~/.claude/CLAUDE.md`. Also look for the reminder line that came with this prompt and starts `self-improve:`; if it is missing, add an INFO line saying the per-prompt reminder hook did not run.
2. **Folders.** `~/.claude/rules/` and `~/.claude/self-improve/` exist. Create whichever is missing and report "created". Then look for `~/.claude/skills/self-improve/`: that folder is a copy installed by hand before the plugin existed, and with it the rules load twice and every hook runs twice. If it is there, report FAIL "earlier copy in ~/.claude/skills/self-improve" and offer to delete that one folder; delete it only after the user's OK.
3. **Notes page.** Run `bash "<plugin folder>/hooks/si.sh" page` from the repo root (no `--open`). PASS if it prints `Notes page: <path>` and `~/.claude/self-improve/notes.html` was just written. Otherwise FAIL with the error text. Do not build the page by hand here; the point is to test the script. From then on the plugin's hook keeps the page current after each turn that changed something.
4. **Settings.** Read `~/.claude/self-improve/settings.md`. Report the values of `mode`, `cap`, `page_refresh`, `secret_guard` and `digest`, or "defaults (auto, 30, on, on, on)" if there is no file. List each `no_save` repo, and say so if the reminder on this prompt says saving is paused for this session or off for this repo. Flag a line with an unknown key or an invalid value.
5. **Repo notes ignored.** If the current folder is inside a git repo, run these two commands at the repo root, one at a time, so their output cannot be mixed up. First `git ls-files ':(icase)CLAUDE.local.md'`: if it prints the file name, in any capitals, git tracks the file; report FAIL and give both readings in the problem line. If the team keeps shared notes in that file on purpose, there is nothing to fix: the plugin then shows each note about this repo to the user before writing it. If it was committed by accident, the user can run `git rm --cached CLAUDE.local.md` and add an ignore line. Do not run either yourself, not even on "fix what you can": untracking a file and editing `.gitignore` change what the team sees, so give the commands and leave them to the user. Then `git check-ignore -q CLAUDE.local.md; echo $?`: 0 means ignored, report PASS. Otherwise report INFO: the capture-knowledge skill makes git ignore it before the first repo note. Outside a repo, report SKIP.

6. **Secret guard.** Three parts.
   - Script: run `bash "<plugin folder>/hooks/secret-guard.sh" --self-test`. It should print `secret guard self-test: ok`. If `bash` cannot be found, or it prints anything else, that is a FAIL; go to "If the secret guard failed".
   - Speed: run `bash "<plugin folder>/hooks/secret-guard.sh" --speed`. It prints three lines: `secret guard speed: <n> ms per call`, `one program start: <n> ms` and `reading 4000 characters one at a time: <n> ms`. Report all three numbers as they are. The guard only starts for writes to the plugin's own files and for shell commands that mention them, so this is the wait on a note or skill save, not on every write. Under 1000 ms is fine. Above that report WARN; above 3000 ms report FAIL, say that `secret_guard: off` in the settings switches it off, and ask the user to report the numbers in the plugin's repository.
   - Hook: prove that the hook is really wired in, on both of its paths. It is filtered to the plugin's files, so a filter that does not match on this machine would switch it off without a sign; these two tries are how that shows.
     1. With the Write tool, try to create `~/.claude/self-improve/guard-test.md` with exactly this content, which is a made-up test value and not a real key: `guard test sk-test-FAKEFAKEFAKE1234FAKE`. The write should be refused with a reason that starts `self-improve secret guard: blocked`.
     2. With the shell tool (Bash, or PowerShell if that is the shell tool here), try to append the same made-up line to the same file, for example `echo 'guard test sk-test-FAKEFAKEFAKE1234FAKE' >> ~/.claude/self-improve/guard-test.md`. It should be refused the same way.

     PASS if both were refused. If either went through, the hook did not run for that path: overwrite the file with the single line `guard test`, report FAIL and say which path (file write or shell) was not guarded. If `secret_guard` is `off` in the settings, skip this part and report INFO "secret guard switched off".
   - Saved text: run `bash "<plugin folder>/hooks/secret-guard.sh" --scan` from the repo root. It names, by file and line, what is already in the notes, the log, the skills and this repo's `CLAUDE.local.md` and looks like a secret; an older version may have let it in. It never prints the value, and neither do you. PASS if it found nothing. Otherwise FAIL: list the places as printed, say that a secret that was saved should also be changed where it is used, and offer to put the place where the secret lives in its stead. Change nothing without the user's OK. A place in a skill the user got from someone else may be a made-up example: say so.
7. **State file.** `~/.claude/rules/self-improve-state.md` holds the dates for the notes check and the weekly look back, and the list of workflows done once. The plugin's hook creates it at the first session start. If it exists, report both dates and the number of done-once lines. If it is missing, report INFO "not created" and do not create it; check 8 says why.
8. **Helper script.** Run `bash "<plugin folder>/hooks/si.sh" --self-test`. It should print `si self-test: ok`. This script writes the first-run welcome, moves the due dates, and builds the reminder on each prompt. If `bash` cannot be found or it prints anything else, report FAIL: the plugin still works from its fixed reminder, but the weekly digest, the notes-check reminder, the welcome, pausing by session and noting first-time procedures are off until Git for Windows is installed. Then run the same script with `--speed`: it prints `prompt hook speed: <n> ms per call`, roughly the wait before each prompt is sent. Report the number; from 1000 ms report WARN, above 3000 ms report FAIL (the hook has 5 seconds, after which a generic reminder is used) and ask the user to report the number in the plugin's repository.
9. **Claude Code's own memory.** Claude Code keeps notes of its own per repo ("auto memory"), next to this plugin's. Run `bash "<plugin folder>/hooks/si.sh" own-memory` from the repo root; it prints the state, the folder, the number of entries and whether the secret guard watches the folder. This check is INFO, never a failure. If the folder is not watched (a custom `autoMemoryDirectory`), say so in one line: a secret written there would not be stopped. Change no setting of Claude Code yourself.

## Report

One line per check, then one line per problem with the next step. Nothing else.

```
self-improve doctor
PASS  session rules loaded
PASS  folders (created ~/.claude/self-improve)
FAIL  notes page: <error>
INFO  settings: defaults (auto, 30, on, on, on)
SKIP  CLAUDE.local.md: not in a git repo
PASS  secret guard: self-test ok, test writes refused (file and shell), 300 ms per call, program start 250 ms, 4000 characters 40 ms, saved text: nothing found
INFO  state file: notes check 2027-01-07, digest 2026-12-15, 0 workflows done once
PASS  helper script: self-test ok, 90 ms per prompt
INFO  Claude Code's own memory: on, 3 entries for this repo, watched by the secret guard
```

## If the session rules are missing

This skill is running, so the skills loaded; the hook that prints the rules at session start did not. Likely causes, most likely first:

- The session started before the install finished. Start a new session and run the doctor again.
- The plugin is not installed or not enabled. `claude plugin list` (in a terminal) or the Installed tab of `/plugin` should show `self-improve@koenrohrer` as enabled. If it is missing, the install command is in the plugin's README. An administrator may block the marketplace or hooks from plugins.
- Two copies are loaded. If `claude plugin list` also shows `self-improve@skills-dir`, an older copy sits in `~/.claude/skills/self-improve/`. Tell the user to delete that folder (do not delete it yourself) and start a new session.
- The hook's shell could run neither the helper script nor `cat`. `/hooks` shows whether the SessionStart hook is registered.

Offer the fallback and wait for the user's OK; never do it unasked: append the contents of the plugin's `context/standing-rules.md` to the user's personal `~/.claude/CLAUDE.md` (create the file if missing; skip if the heading is already in it). Tell the user that this copy does not update with the plugin and should be removed once the hook works, so the rules do not load twice.

## If the secret guard failed

The guard is a bash script; on Windows without Git Bash a PowerShell script takes its place. When it takes over 30 seconds, is missing, ends with an error or ends without having looked (an empty file, one that was cut short, Windows line endings on a Mac or Linux), file edits in the notes folders (`~/.claude/rules` and `~/.claude/self-improve/notes`) and of a repo's `CLAUDE.local.md` are stopped, with Claude Code 2.1.295 or newer; every other write goes through unchecked, shell commands too. Say which part failed, and which of the two it is:

- `bash` not found, and the test line was written: neither script runs. PowerShell scripts may be blocked on this computer. Installing Git for Windows fixes it. Do not edit the plugin's files to silence it: the plugin folder is Claude Code's own copy and is replaced on every update.
- The self-test printed `this script has Windows line endings`: the file was converted on the way in and is not running. Tell the user to reinstall: `claude plugin uninstall self-improve@koenrohrer`, then the install command from the README. If it comes back, it is a packaging bug to report in the plugin's repo.
- The self-test passed but the test write went through: the script works and the hook is not registered. `/hooks` shows whether a PreToolUse hook from self-improve is listed. Start a new session and try again; an administrator may also block hooks from plugins. Since 0.2.20 the hook is also filtered to the plugin's own files (an `if` condition per handler in `hooks/hooks.json`); if a test write goes through on a current Claude Code, that filter did not match the path on this machine. Ask the user to report it in the plugin's repository together with the path that was written and the Claude Code version (`claude --version`).
- The self-test reported a failed case: show the line and offer to look into the script after the user's OK.

In every case say this plainly: the rule "never save secret values" still applies without the guard; the guard is only the safety net.

## If the notes page script failed

Show the error. If `bash` itself cannot be found, the helper script cannot run: say that the notes-page skill then falls back to its PowerShell script or builds the page by hand, and that the page will not update by itself.

If the script ran and printed `Notes page could not be built: <reason>`, report the reason. A missing template means the plugin files are incomplete: tell the user to reinstall. Do not edit the plugin's files.
