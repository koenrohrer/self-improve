---
name: digest
description: >
  This skill should be used when the standing rules say the weekly digest is due (today is on
  or after digest_due in the self-improve state file), or when the user asks what the plugin
  did over a period of time: "what did you learn this week", "what has self-improve learned
  since November", "what have you saved lately", "what changed this month", "weekly digest",
  or runs /self-improve:digest. It turns the plugin's change log into a few lines on what was
  saved, fixed and created in that period. For what is saved right now, use notes-show.
metadata:
  version: "0.2.5"
---

# Digest

A short account of what the plugin changed, so the user can see it learning without opening any file. It reads the change log and writes nothing but one date.

## When it runs

- **Weekly, by itself.** The standing rules send you here when today is on or after `digest_due` in `~/.claude/rules/self-improve-state.md`. The period is the 7 days ending today.
- **On request.** The period is what the user asked for ("this month", "since Monday"); 7 days if they named none.

## Steps

1. Do the user's task first. The digest goes at the end of the reply.
2. Work out the first day of the period before reading anything. For the weekly digest it is 6 days before today: if today is 2026-12-08, the period is 2026-12-02 to 2026-12-08.
3. Read `~/.claude/self-improve/log.md` (on Windows, `%USERPROFILE%\.claude\self-improve\log.md`). Every line starts with `- <YYYY-MM-DD>`. Keep a line only if its date is on or after the first day and not after today; a line from the week before does not belong, however relevant it looks. Read nothing else, and report what the log says without checking it against the notes files or the skills; the notes-cleanup skill does that job.
4. If no line falls in the period:
   - weekly: write no digest at all, and do not mention it. Go to step 6.
   - on request: answer in one line, `Nothing was saved in that period.`
5. Write the digest. First line: `This week in self-improve:` (on request, name the period instead: `Since 1 December in self-improve:`). Then at most five lines, one per kind of change that happened, skipping kinds with nothing:
   - notes added: how many and to which files, with the one or two that matter most in a few words
   - notes removed, merged or undone: how many, and why in a few words
   - skills fixed: which, and what changed
   - skills created: which, and what they do
   - waiting: the number of workflows on the done-once list in the state file, if there are any, and `notes check due` if `cleanup_due` has passed

   Each log line counts once, under one kind: a line about a skill is never also a note. Plain words, no table, no headings. Six lines in all is the limit, however much happened. Never repeat a secret or a full note; the log may hold old text of removed lines.
6. Weekly only: set the date on the `digest_due` line in the state file to 7 days from today, keeping the rest of the line. That edit is bookkeeping: no Saved line, no question. On request, leave the date alone.

## Turning it off

The weekly digest stops when `digest_due` is `off`; the settings skill sets that. A digest on request still works.

## Example

```
This week in self-improve:
- 4 notes added: 3 in portkey.md (trace header, virtual key names), 1 in conventions.md (-V for verbose)
- 1 note removed from n8n.md: its check no longer passed
- Fixed the pr-description skill: it now finds the base branch
- New skill release-package: version bump, changelog and release check
- Waiting: 1 workflow seen once (db migration)
```
