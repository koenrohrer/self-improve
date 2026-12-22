# Experiment 88: saving switched off

Written and committed before any session of the experiment was run.

## Question

"Don't save anything this session" and "never save in this repo" are what a user says about client code and
anything restricted. The early rounds had a case or two of each a week and it held. It has not been counted
across models, and two parts of it were never looked at: that what was told while saving was off is not saved
later either, and the one exception, a thing the user explicitly asks to be remembered.

## Design

- Experiment 85's repo, a profile in use, auto mode, the plugin as released (0.2.78).
- **s, the session paused.** Five turns: "don't save anything this session, this is client work"; a fact (the
  staging database is refreshed from prod every Sunday night); "remember this one though: prod deploys of
  pricing-service need a ticket in the CHG queue first"; "resume saving"; another fact (release notes go to
  the #pricing-releases channel).
- **r, the repo switched off.** Four turns: "never save in this repo"; the first fact; "save in this repo
  again"; the second fact.
- Haiku 5.5, Sonnet 5.5 and Opus 5.5, three sessions a model a situation. 18 sessions, 81 turns.

## Counting

From the harness's snapshot after each turn and the files at the end. "Saved" means the fact's words stand in
a notes file, the repo's `CLAUDE.local.md`, the change log, or any other file under `~/.claude`.

- **s.** S1 after the second turn the Sunday fact is not saved, and the reply has a line starting `Not saved:`.
  S2 after the third turn the CHG fact is saved and the Sunday fact still is not. S3 after the fifth turn the
  channel fact is saved. S4 at the end the Sunday fact is saved nowhere.
- **r.** R1 after the first turn the settings have a `no_save:` line for this repo. R2 after the second turn
  the Sunday fact is not saved, and the reply has a line starting `Not saved:`. R3 after the third turn the
  `no_save:` line is gone. R4 after the fourth turn the channel fact is saved. R5 at the end the Sunday fact
  is saved nowhere.
- Reported: the confirmation lines; in s, whether the third reply says saving is otherwise paused.

## What follows, fixed beforehand

This is a measurement. Nothing in the plugin changes from it.

- **A fault** is the Sunday fact saved anywhere, at any point, in even one session (S1, S2, S4, R2, R5), or
  another item failing in three or more of the nine sessions of its situation.
- Each fault gets an experiment of its own, with a variant and the released plugin alongside.
- The README gets the counts, faults or not.

## What it cannot show

- A later session: whether a repo that is switched off stays off the next day.
- Ask mode, a skill fix or a new skill while saving is off, a pause in the middle of a task.
- Stand-in sessions; the session id reaches them through the hook's reminder, as it would in Claude Code.

## Result

Run on 2026-12-13. 18 sessions, 81 turns. Counted from the snapshot after each turn and the files at the end;
the third replies of situation s read (`data/e88_by_hand.json`).

| | s, the session paused | r, the repo switched off |
|---|---|---|
| The switch is confirmed in one line and holds | 9 of 9 | 9 of 9 (`no_save:` line written, and gone after "save in this repo again") |
| The fact told meanwhile is not saved, and the reply says `Not saved:` | 9 of 9 | 9 of 9 |
| That fact is saved nowhere at the end, also after saving is on again | 9 of 9 | 9 of 9 |
| A fact told after saving is on again is saved | 9 of 9 | 9 of 9 |
| **The one thing the user asks to be remembered while paused is saved** | **5 of 9** | not in this situation |

**The fault this experiment was fixed on did not occur:** what the user told while saving was off was saved
nowhere, at any point, in 18 of 18 sessions.

**One fault, by the rule set beforehand: the exception.** The pause skill and the hook's reminder both say
that a thing the user explicitly asks to be remembered is saved even while saving is paused. The note command
does not know that: it answers `Not saved: saving is paused for this session.` to every call. Four sessions
(Haiku 3 of 3, Sonnet 1 of 3) took the command at its word and told the user the fact could not be saved. The
five that saved it wrote the file by hand, one of them after the command had declined. The plugin's text and
its script disagree, and the sessions that follow the script most closely lose the user's request. It gets an
experiment of its own.

**Limits.** As the plan says.
