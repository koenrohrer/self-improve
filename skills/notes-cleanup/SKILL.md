---
name: notes-cleanup
description: >
  This skill should be used when the user asks to "clean up my notes", "check my notes",
  "are my notes still right", "prune what you've saved", or runs /self-improve:notes-cleanup.
  It re-checks saved notes against the current repo, removes what no longer holds, and
  keeps each notes file under the configured size cap.
metadata:
  version: "0.2.37"
---

# Notes cleanup

Saved knowledge goes stale, and a wrong note that loads every session is worse than no note. Run this about once a month, or whenever notes seem off.

## Scope

Work on files that start with `<!-- managed by self-improve -->` in `~/.claude/rules/` (on Windows, `%USERPROFILE%\.claude\rules`), plus `CLAUDE.local.md` in the current repo if it exists. Leave every other file alone. `CLAUDE.local.md` may hold the user's own text: touch only its lines in the fact format (`- ... (YYYY-MM, told by user)` or `found by Claude`).

Read `~/.claude/self-improve/settings.md` first if it exists, for `mode` and `cap`. Without it the mode is auto and the cap is 30.

## For each line

- **"told by user" lines:** keep them. If the current repo plainly contradicts one, do not delete it; list it in the report so the user can decide, and log the question as one line (`- <YYYY-MM-DD> <file name>: asked about "<the line>" (unanswered)`).
- **Lines that do not say what they apply to** ("Prod applies need a change ticket": which tool, which repo?), and lines about one system that sit in `conventions.md`: these get applied to the wrong work. Propose a rewording that names the tool, system or repo, and a move to that tool's or activity's file. If you cannot tell what a line applies to, ask. Rewording and moving keep the fact, so in auto mode apply them and report them; in ask mode list them.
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

After the notes are done (in ask mode: once the user has answered), update `~/.claude/rules/self-improve-state.md` if it exists:

- set the date on the `cleanup_due` line to 30 days from today, keeping the rest of the line
- under `## Done once`, remove lines dated more than 90 days ago; a workflow not repeated in that time is not worth a skill

A managed notes file that has no fact lines left holds nothing: delete it and say so in the summary. This is not deleting a note.

These edits are bookkeeping: make them in either mode, leave them out of the log, and do not mention the state file or its dates in the reply. The one exception: name any expired done-once lines in the summary in a few words.

## Skills created by the plugin

Read `~/.claude/self-improve/log.md`, if it exists, for skills this plugin created. For each one, confirm the commands and paths it names still exist in the current repo where that can be checked. Fix small problems with the skill-upkeep skill. Do not delete or archive any skill without the user's OK; list the candidates instead.

Also read each of these skills against the notes, which needs no repo:

- A note describes a step of the workflow the skill covers (a tag format, a message to post afterwards) and the skill lacks it: propose adding the step.
- The skill contains a requirement that a note states for a different tool or system (a Terraform rule inside an n8n skill): propose removing it.

List these as proposals with the exact line; apply them only after the user's OK. Log each proposal as one line (`- <YYYY-MM-DD> <skill name> skill: proposed "<the line>" (not applied)`). A proposal the log shows was already made in an earlier check and not taken up is not spelled out again: count it in one line (`Still open: 2 proposals for add-gateway-route, a question about the 250 USD line`). The same goes for a question to the user that an earlier check already asked.

## Size

Notes cost context in every session, so check how much is loaded here: add up the characters of the managed files in `~/.claude/rules` (not the state file) and of this repo's `CLAUDE.local.md` (`wc -c` on those files). Up to 4,000 characters is fine and gets no mention. Over that, say so in the summary in one line with the number, and propose the smallest change that brings it back under, without applying it:

- lines that say the same thing, merged into one;
- a line that carries an example or a reason the rule does not need, shortened;
- a topic file in `~/.claude/rules` whose lines all concern one repo, moved into that repo's `CLAUDE.local.md`, where it loads only when you work there;
- lines in `working-style.md` that are about a tool or a kind of work and not about how to work with the user, moved to the topic file they belong to.

Log each proposal as one line ending in `(not applied)`, as above, and do not repeat one the log already shows.

## Claude Code's own memory

Claude Code keeps notes of its own for each repo ("auto memory"). A fact that sits in both stores drifts: one copy gets corrected, the other keeps loading. Run `bash "${CLAUDE_PLUGIN_ROOT}/hooks/si.sh" own-memory` from the repo root. If the state is `off` or there are no entries, skip this section without a word. Otherwise read `MEMORY.md` in that folder and the entries it lists, and compare them with the notes:

- **The same fact in both:** propose removing it from Claude Code's memory (the entry file and its line in `MEMORY.md`), since the note is the copy the user can see and undo.
- **The two disagree:** do not pick one. Show both lines and ask which is right; then correct the note with the capture-knowledge skill and propose the change to the memory entry.
- **An entry that holds a secret value:** say which file, without repeating the value, and propose removing the value now.

Everything in this section is a proposal: that folder belongs to Claude Code, so change it only after the user's OK, in either mode. Entries that are only there (the state of the work, where things are) are fine and get no mention. Log each proposal as one line ending in `(not applied)`, as above.

## Report

Append one line per change to `~/.claude/self-improve/log.md` in the form the capture-knowledge skill uses (`- <YYYY-MM-DD> <file name>: <what changed>`), including the text of each removed line so it can be restored. Lines that were only looked at get no log line: a check that changed nothing logs nothing but its proposals and questions. End with a short summary: what was removed, merged or corrected and why, lines that need the user's decision, and skills that were fixed or look broken. Say what was kept in one line with counts ("kept 48 lines, 41 of them yours"), not line by line: the user wants to know what changed and what needs them. When nothing changed, the summary is one line (`Notes check done: nothing to change, <n> notes in <m> files.`) followed only by what needs the user's decision, if anything does. Leave the notes page alone; the plugin's hook rebuilds it.
