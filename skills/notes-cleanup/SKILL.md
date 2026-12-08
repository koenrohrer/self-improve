---
name: notes-cleanup
description: >
  This skill should be used when the user asks to "clean up my notes", "check my notes",
  "are my notes still right", "prune what you've saved", or runs /self-improve:notes-cleanup.
  It re-checks saved notes against the current repo, removes what no longer holds, and
  keeps each notes file under the configured size cap.
metadata:
  version: "0.2.5"
---

# Notes cleanup

Saved knowledge goes stale, and a wrong note that loads every session is worse than no note. Run this about once a month, or whenever notes seem off.

## Scope

Work on files that start with `<!-- managed by self-improve -->` in `~/.claude/rules/` (on Windows, `%USERPROFILE%\.claude\rules`), plus `CLAUDE.local.md` in the current repo if it exists. Leave every other file alone. `CLAUDE.local.md` may hold the user's own text: touch only its lines in the fact format (`- ... (YYYY-MM, told by user)` or `found by Claude`).

Read `~/.claude/self-improve/settings.md` first if it exists, for `mode` and `cap`. Without it the mode is auto and the cap is 30.

## For each line

- **"told by user" lines:** keep them. If the current repo plainly contradicts one, do not delete it; list it in the report so the user can decide.
- **"found by Claude" lines with a check:** re-run the check only if it is read-only (a search, reading a file, listing something). Never re-run a check that writes, deploys, sends anything or calls the network; mark those "not re-checked".
  - Check passes: keep the line and update its month.
  - Check fails: remove the line.
  - Check cannot run here (the fact belongs to another repo): keep the line if its month is within the last three months, remove it if older.
- **"found by Claude" lines without a check:** remove them.

Then tidy each file: merge lines that say the same thing, and bring the file to the cap (30 lines of facts unless settings say otherwise) or fewer by dropping the least useful "found by Claude" lines first. If a file is still over the cap with only "told by user" lines left, do not drop them; list the file in the report.

## Applying the changes

- **Auto mode:** apply the changes. The user asked for this cleanup, so removing stale lines from notes files needs no further OK.
- **Ask mode:** run the checks, then list every proposed removal, merge and month update per file and wait for the user's OK before writing anything.

## State file

After the notes are done (in ask mode: once the user has answered), update `~/.claude/rules/self-improve-state.md` (create it from the template in the standing rules if it is missing):

- set `cleanup_due` to 30 days from today
- under `## Done once`, remove lines dated more than 90 days ago; a workflow not repeated in that time is not worth a skill

These edits are bookkeeping: make them in either mode, leave them out of the log, and do not mention the state file or its dates in the reply. The one exception: name any expired done-once lines in the summary in a few words.

## Skills created by the plugin

Read `~/.claude/self-improve/log.md`, if it exists, for skills this plugin created. For each one, confirm the commands and paths it names still exist in the current repo where that can be checked. Fix small problems with the skill-upkeep skill. Do not delete or archive any skill without the user's OK; list the candidates instead.

## Report

Append one line per change to `~/.claude/self-improve/log.md` in the form the capture-knowledge skill uses (`- <YYYY-MM-DD> <file name>: <what changed>`), including the text of each removed line so it can be restored. End with a short summary: lines kept, lines removed and why, lines that need the user's decision, and skills that look unused or broken. If anything was written, refresh the notes page as the last step of the capture-knowledge skill describes.
