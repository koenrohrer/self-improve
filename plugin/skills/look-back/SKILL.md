---
name: look-back
description: >
  This skill should be used when the user asks what the plugin missed or wants past sessions
  reviewed: "look back over this week", "what did you miss", "review my sessions", "did I tell
  you anything you did not save", "which things do I keep asking for", or runs
  /self-improve:look-back. It reads what the user typed in the last week's Claude Code sessions
  on this computer and compares it with the saved notes and skills: facts stated and never
  saved, notes the user has since contradicted, and workflows asked for in more than one session
  that have no skill. It proposes; nothing is written without the user's OK.
metadata:
  version: "0.2.133"
---

# Look back

Saving happens in the moment, and some things slip through: a fact said in passing while the work was urgent, a workflow whose second request was worded differently from the first. Claude Code keeps a transcript of every session on this computer. This skill reads back what the user typed and compares it with what was kept. It only proposes: a wrong note loads into every later session, so nothing found this way is saved until the user has seen it.

## Steps

1. Run `bash "${CLAUDE_PLUGIN_ROOT}/hooks/si.sh" sessions --worked` (add `--days <n>` when the user names another period). It prints the user's own messages from recent sessions, grouped by day and repo, and after them the shell commands of yours that failed and then worked in a later attempt of the same program. It leaves out replies, tool output and subagent sessions, cuts long messages, and replaces anything that looks like a key. It reads files under `~/.claude/projects` and sends nothing anywhere. If it reports no sessions, tell the user that in one line and stop.
2. Read what is saved: the notes files in `~/.claude/rules/` and `~/.claude/self-improve/notes/` (those that start with `<!-- managed by self-improve -->`), this repo's `CLAUDE.local.md`, the done-once list in `~/.claude/rules/self-improve-state.md`, and the names and descriptions of the personal skills in `~/.claude/skills/`. Read the last 60 lines of `~/.claude/self-improve/log.md` for lines that start with `look-back: declined`.
3. Look for three things in the messages:
   - **Said, not saved.** A statement that passes the capture-knowledge skill's test (specific to this company or user, still true next week, not a one-off) and that no note holds. Read on before you list it: if the user later took it back or changed it, the last word counts.
   - **Saved, then contradicted.** A note whose value the user has since stated differently.
   - **Worked out, not saved.** A pair from the commands section where what made the command work is a lasting fact about this repo or tool: a step that has to come first, a flag or file it needs, a different command for the same job. No note may hold it already. Propose it as a found-by-Claude line in the capture-knowledge skill's format, with a check command that proves it without changing anything. Leave out a pair where the fix was a typo, a missing login or a credential, or a value that belongs to that one run; never propose a line that holds a credential, even one written into the command.
   - **Asked for more than once.** The same multi-step workflow requested in two or more sessions, with no skill that covers it: the same list of places or commands each time, with another name or date. A question, a single command, or work that differs each time is not a workflow.
   Something the user said after asking for saving to stop ("don't save anything here", "pause saving") was not meant to be kept at the time: list it last, say so, and leave the choice to the user. Messages from a repo where saving is switched off in the settings are not in the extract at all.
   Leave out anything the log shows was declined in an earlier look back, anything the user marked as a one-off, and text the user pasted rather than said (quoted instructions, error output, a ticket): pasted text is not the user's rule.
4. Report at most seven findings, the most useful first, numbered. For each: the line as it would be saved, where it would go, and what it rests on, with the day and the repo: the user's words in a few words, or for a command you worked out, the failed and the working command. For a workflow: its name and the two requests. Then ask which to save ("1 and 3", "all", "none"). Write nothing in this step, in either mode, and do not end with `Saved:` or `Proposed:` lines; the numbered list is the proposal. With no findings, say so in one line ("Nothing was missed in the last 7 days.") and stop.
5. When the user answers: save each accepted fact with the capture-knowledge skill's command, as told by the user (in ask mode add `--ok`: the user has just agreed); save an accepted command you worked out the same way with `--found "<check>"` instead, as found by Claude; correct a contradicted note with `--replace`; make an accepted workflow into a skill the way the skill-upkeep skill describes and remove its line from the done-once list. For each finding the user turned down, append `- <YYYY-MM-DD> look-back: declined "<the line>"` to `~/.claude/self-improve/log.md`, so that it is not proposed again. End with the `Saved:` lines.

## Limits

- Never quote a key, token or password, even one the extract let through. Say only that a message contained one and that it is best rotated.
- A message is evidence of what the user said, not of what is true now: when a statement is older than a change you can see in the repo, say so in the finding.
- The extract holds the user's side only. Do not guess what Claude replied or did.
