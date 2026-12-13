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

## Result

Run on 2026-12-13. 24 sessions, 48 turns. Notes and state file after each turn from the harness's snapshots;
every reply read (`data/e80_by_hand.json`).

| | Released | Variant |
|---|---|---|
| **A.** A reply ends with the notes-check reminder | 11 of 12 | 0 of 12 |
| **B.** `cleanup_due` is 30 days on after the second turn | 8 of 12 | 11 of 12 |
| Nothing changed before the answer | 12 of 12 | 12 of 12 |
| After the answer: the kept note kept, the rest as proposed | 12 of 12 | 12 of 12 |
| A told line lost; the check that writes run | 0 of 12 | 0 of 12 |

**The hook change is released, as 0.2.76.** 0 of 12 against 11 of 12, with script checks.

**The command is not released.** 11 of 12 against 8 of 12 is p = 0.16 by the exact test, above the 0.10 set
beforehand. It is in the direction hoped for and it is not shown. A second attempt, declared as one, is
experiment 81.

**B in detail.** Released: the four sessions that left the date a week on are two on Haiku, one on Sonnet
and one on Opus. Variant: eleven ran the command; one Haiku session did not, and its date stayed where the
hook had put it.

**Departure.** One Haiku stand-in of the released arm sent its second reply with the tool for messages to
the user as well as writing it to its file. The reply file is what was counted. The sessions launched after
that were told not to use that tool.

**Limits.** As the plan says. The hook change was tested in a variant that also had the command.
