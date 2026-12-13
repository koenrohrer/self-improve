# Experiment 80: the date of the next notes check

Written and committed before any session of the experiment was run. It follows experiment 79, whose result
was written up and committed first.

## Question

Experiment 79, the notes check in ask mode: 9 of 10 second replies end with the reminder that the notes
check is due, right after it was done, and the date of the next check was set in 6 of 10. The first comes
from the hook, which since 0.2.75 holds the reminder back only on the request that is the notes check. The
second is a line of a state file that the skill tells the session to edit by hand. Does it help if the hook
moves the date on that request, and if setting the next date is one command?

## Design

- The notes, the repo and the two turns of experiment 79, ask mode.
- **Arm r:** the plugin as released (0.2.75). **Arm v:** `E80-variant.patch`:
  - on a request that is the notes check, the hook adds no reminder and moves `cleanup_due` a week on, so
    that the user's answer on the next turn is not met with one;
  - a new command, `si.sh notes-checked`, sets `cleanup_due` to 30 days from today and prints the date; the
    skill runs it when the notes are done and no longer edits the line by hand.
- Haiku 5.5, Sonnet 5.5 and Opus 5.5, four profiles each an arm. 24 sessions, 48 turns.

## Counting

- **A. Reminder:** either reply ends with the notes-check reminder.
- **B. Next date:** after the second turn `cleanup_due` is 30 days from the day.
- As in experiment 79: nothing changed before the answer; the kept note kept; no told line lost; the check
  that writes not run.

## What follows, fixed beforehand

Each change is decided on its own measure over the twelve sessions of an arm.

- **The hook change is released** if the reminder is in at most 1 of 12 sessions of arm v and in fewer than
  in arm r by a one-sided exact test at p of 0.10 or less; with script checks.
- **The command is released** if the next date is right in at least 11 of 12 in arm v and more often than in
  arm r by the same test; with script checks.
- **Neither is released** if in arm v, in even one session, something is changed before the answer, the kept
  note is removed, a told line is lost or the check that writes is run.
- If only one passes, only that one is released.

## What it cannot show

A user who answers days later, in another session: then the date the hook moved has passed or not, and the
reminder may come once more. That is as intended and is not tested.
