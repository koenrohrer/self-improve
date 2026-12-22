---
name: digest
description: >
  This skill should be used when the self-improve reminder on a prompt says the weekly digest
  is due, or when the user asks what the plugin
  did over a period of time: "what did you learn this week", "what has self-improve learned
  since November", "what have you saved lately", "what changed this month", "weekly digest",
  or runs /self-improve:digest. It turns the plugin's change log into a few lines on what was
  saved, fixed and created in that period. For what is saved right now, use notes-show.
metadata:
  version: "0.2.126"
---

# Digest

A short account of what the plugin changed, so the user can see it learning without opening any file. It reads the change log and, for the weekly digest, what the user typed that week. It writes nothing.

## When it runs

- **Weekly, by itself.** The reminder on a prompt sends you here when the digest is due and names the period: from the day the last digest was due (or the day the plugin was installed) to today. That is usually eight days, and more if the user was away. The plugin's hook has already moved the due date; leave it alone.
- **On request.** The period is what the user asked for ("this month", "since Monday"); 7 days if they named none.

## Steps

1. Do the user's task first. The digest goes at the end of the reply.
2. Fix the period before reading anything. For the weekly digest, use exactly the two days the reminder names, even though that is more than seven days. On request with no period named, it is the 7 days ending today: if today is 2026-12-08, that is 2026-12-02 to 2026-12-08.
3. Read `~/.claude/self-improve/log.md` (on Windows, `%USERPROFILE%\.claude\self-improve\log.md`). Every line starts with `- <YYYY-MM-DD>`. Keep a line only if its date is on or after the first day and not after today; a line from the week before does not belong, however relevant it looks. For the list read nothing else, and report what the log says without checking it against the notes files or the skills; the notes-cleanup skill does that job.
4. If no line falls in the period:
   - weekly: write no digest at all, and do not mention it.
   - on request: answer in one line, `Nothing was saved in that period.`
5. Write the digest. First line: `This week in self-improve:` (on request, name the period instead: `Since 1 December in self-improve:`). Then at most five lines, one per kind of change that happened, skipping kinds with nothing:
   - notes added or changed: how many and to which files, with the one or two that matter most in a few words. A rule the user gave or corrected this week belongs here by name
   - notes removed, merged or undone: how many, and why in a few words
   - skills fixed: which, and what changed
   - skills created: which, and what they do
   - waiting: the number of workflows on the done-once list in the state file, if there are any, and `notes check due` if `cleanup_due` has passed

   Each log line counts once, under one kind: a line about a skill is never also a note. A line that says `proposed ... (not applied` or `asked about ... (unanswered` records a proposal or a question, not a change: leave it out. A line that adds a note or replaces one with a new value counts as added or changed, also when the same line drops or merges another to make room: the new rule is what the user wants to see. Plain words, no table, no headings. Six lines in all is the limit, however much happened. Never repeat a secret or a full note; the log may hold old text of removed lines.

The digest is the last thing in the reply. Add nothing about how it was made: not the period you used, not the due date, not whether anything was saved this turn.

A weekly digest (not one the user asked for) ends with a short look back, after the list. Run `bash "${CLAUDE_PLUGIN_ROOT}/hooks/si.sh" sessions --days 8 --worked` and read what is saved, the way steps 1 to 3 of the look-back skill describe, for "said, not saved" and "worked out, not saved" only. If the user said something in the period that passes that test, or a command of yours was worked out the way that skill describes, and no note holds it, add the line `Not saved this week:` and at most three numbered lines, the most useful first, each the line as it would be saved and where, with what it rests on in a few words: the user's words, or the failed and the working command. When the reminder says only the look back is due (a week in which nothing was saved), there is no digest list: end the reply with this short look back alone, or with nothing at all if it finds nothing. What happens next depends on the mode in `~/.claude/self-improve/settings.md`. **In auto mode (the default)**, save each of them in this turn, the way step 5 of the look-back skill says (a statement as told by the user, a command you worked out with `--found "<check>"`), head the lines `Saved from this week:` instead, and end with one line: `Say "undo 2" or "undo all" to take one back.` (for one line: `Say "undo" to take it back.`); if there were more than three, add to that line: `There are more: say "look back".` When the user then says undo, remove those lines with the capture-knowledge skill's `--remove`. A line that holds a key, token or password, or that you are not sure the user meant to last, is not saved: leave it out. **In ask mode** (`mode: ask`), write nothing in this turn and end with one line that fits how many there are. For one: `Say "save it" or "no".` For two or three: `Say which to save: "1 and 2", "all" or "none".` If there were more than three, add to that line: `There are more: say "look back".` When the user answers, do what step 5 of the look-back skill says. If nothing was said and not saved, or the command cannot run, add nothing after the list.

## Turning it off

The weekly digest stops when `digest: off` is in the settings; the settings skill sets that. A digest on request still works.

## Example

```
This week in self-improve:
- 4 notes added: 3 in portkey.md (trace header, virtual key names), 1 in conventions.md (-V for verbose)
- 1 note removed from n8n.md: its check no longer passed
- Fixed the pr-description skill: it now finds the base branch
- New skill release-package: version bump, changelog and release check
- Waiting: 1 workflow seen once (db migration)
```
