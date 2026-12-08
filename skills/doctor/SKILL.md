---
name: doctor
description: >
  This skill should be used when the user asks to "check self-improve", "is self-improve
  working", "why is self-improve not saving anything", says they just installed or updated
  the self-improve plugin, or runs /self-improve:doctor. It verifies the install on this
  machine (session rules, folders, notes page, settings, git ignore) and reports a short
  pass/fail list.
metadata:
  version: "0.2.4"
---

# Doctor

Verify that the self-improve plugin works on this machine and report a short pass/fail list. Without the user's OK, write only three things: the two folders in check 2 and the notes page in check 3. Everything else is read-only.

On Windows, `~/.claude` is `%USERPROFILE%\.claude`. The plugin folder is two levels above this skill's folder.

## Checks

Run all five, in order, even when one fails.

1. **Session rules.** Look in this session's context for the heading "Self-improvement rules (from the self-improve plugin)". Judge from context only; reading the file from disk proves nothing. PASS if it is there. If it is there only because `~/.claude/CLAUDE.md` contains it, PASS and say "via CLAUDE.md". If it appears twice, say so and offer to remove the copy from `~/.claude/CLAUDE.md`. Also look for the reminder line that came with this prompt and starts `self-improve: before ending this turn`; if it is missing, add an INFO line saying the per-prompt reminder hook did not run.
2. **Folders.** `~/.claude/rules/` and `~/.claude/self-improve/` exist. Create whichever is missing and report "created".
3. **Notes page.** Run the build command in the notes-page skill once, the way that skill describes, but without `-Open` and without `-Quiet`. PASS if the script prints the page path and `~/.claude/self-improve/notes.html` was just written. Otherwise FAIL with the error text. Do not build the page by hand here; the point is to test the script.
4. **Settings.** Read `~/.claude/self-improve/settings.md`. Report the values of `mode`, `cap` and `page_refresh`, or "defaults (auto, 30, on)" if there is no file. Flag a line with an unknown key or an invalid value.
5. **Repo notes ignored.** If the current folder is inside a git repo, run `git check-ignore -q CLAUDE.local.md` at the repo root. PASS if it is ignored. If not, report INFO: the capture-knowledge skill adds it to `.git/info/exclude` before the first repo note. FAIL if `git ls-files CLAUDE.local.md` shows the file is tracked. Outside a repo, report SKIP.

## Report

One line per check, then one line per problem with the next step. Nothing else.

```
self-improve doctor
PASS  session rules loaded
PASS  folders (created ~/.claude/self-improve)
FAIL  notes page: <error>
INFO  settings: defaults (auto, 30, on)
SKIP  CLAUDE.local.md: not in a git repo
```

## If the session rules are missing

This skill is running, so the skills loaded; the hook that prints the rules at session start did not. Likely causes, most likely first:

- The session started before the install finished. Start a new session and run the doctor again.
- The plugin did not load as a plugin. The folder `~/.claude/skills/self-improve/` must contain `.claude-plugin/plugin.json` directly, and `/plugin` should list self-improve. An administrator may block plugins in the skills folder or hooks from plugins.
- The hook's shell could not run `cat`. `/hooks` shows whether the SessionStart hook is registered.

Offer the fallback and wait for the user's OK; never do it unasked: append the contents of the plugin's `context/standing-rules.md` to the user's personal `~/.claude/CLAUDE.md` (create the file if missing; skip if the heading is already in it). Tell the user that this copy does not update with the plugin and should be removed once the hook works, so the rules do not load twice.

## If the notes page script failed

Show the error. If PowerShell itself is missing or blocked by policy, the script cannot be fixed; say that the notes-page skill then builds the page by hand, and that automatic page refresh will not work, so `page_refresh: off` is the sensible setting.

If the script ran and raised an error, offer to fix `scripts/notes-page.ps1` in the plugin's `skills/notes-page/` folder and wait for the user's OK. First copy the file to `~/.claude/self-improve/backups/notes-page.ps1-<YYYYMMDD-HHMM>.bak`, then make the smallest change, run the check again, and report the result. Mention that a plugin update may overwrite the fix.
