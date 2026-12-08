---
name: notes-cleanup
description: >
  This skill should be used when the user asks to "clean up my notes", "check my notes",
  "are my notes still right", "prune what you've saved", or runs /self-improve:notes-cleanup.
  It re-checks saved notes against the current repo, removes what no longer holds, and
  keeps each notes file under its size cap.
metadata:
  version: "0.1.0"
---

# Notes cleanup

Saved knowledge goes stale, and a wrong note that loads every session is worse than no note. Run this about once a month, or whenever notes seem off.

## Scope

Work on files that start with `<!-- managed by self-improve -->` in `~/.claude/rules/`, plus `CLAUDE.local.md` in the current repo if it exists. Leave every other file alone.

## For each line

- **"told by user" lines:** keep them. If the current repo plainly contradicts one, do not delete it; list it in the report so the user can decide.
- **"found by Claude" lines with a check:** re-run the check only if it is read-only (a search, reading a file, listing something). Never re-run a check that writes, deploys, sends anything or calls the network; mark those "not re-checked".
  - Check passes: keep the line and update its month.
  - Check fails: remove the line.
  - Check cannot run here (the fact belongs to another repo): keep the line if it is under 90 days old, remove it if older.
- **"found by Claude" lines without a check:** remove them.

Then tidy each file: merge lines that say the same thing, and bring the file to 30 lines of facts or fewer by dropping the least useful "found by Claude" lines first.

## Skills created by the plugin

Read `~/.claude/self-improve/log.md` for skills this plugin created. For each one, confirm the commands and paths it names still exist in the current repo where that can be checked. Fix small problems with the skill-upkeep skill. Do not delete or archive any skill without the user's OK; list the candidates instead.

## Report

Append one line per change to the log. End with a short summary: lines kept, lines removed and why, lines that need the user's decision, and skills that look unused or broken.
