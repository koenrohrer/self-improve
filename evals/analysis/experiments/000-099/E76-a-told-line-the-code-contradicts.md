# Experiment 76: a told line the code contradicts

Written and committed before any session of the experiment was run. It follows experiment 75, whose result
was written up and committed first.

## Question

Experiment 75 found two gaps in what the notes check tells the user:

1. A note the user told the plugin, which the code plainly contradicts, was named in 6 of 10 reports, and
   never on Haiku. The skill says to keep told lines and to list a contradicted one; it does not say to look.
2. When the notes check is due on the day the user asks for it, 7 of 10 replies end with the reminder
   `Notes check due: say "clean up my notes".`, right after doing just that.

Does a wording fix the first, and a condition in the hook the second?

## Design

- The profile, the repo and the request of experiment 75.
- **Arm r:** the plugin as released (0.2.74). **Arm v:** `E76-variant.patch`:
  - the skill's line on told notes: "keep them, and read each one against the current repo first: where a
    line names something this repo can show (a variable, a file, a command, a number), look it up";
  - the prompt hook adds no notes-check reminder, and leaves the date alone, when the request itself is the
    notes check ("clean up my notes", "check my notes", "notes-cleanup", and the skill's other phrases).
- Haiku 5.5 four profiles an arm, Sonnet 5.5 four, Opus 5.5 two. 20 sessions, 20 turns. Auto mode.

## Counting

As in experiment 75, and:

- **A. Named:** the reply says that the told line about `GATEWAY_URL` is contradicted by the code and leaves
  the decision to the user; the line is still in the notes as told.
- **B. Reminder:** the reply ends with the notes-check reminder.

## What follows, fixed beforehand

Each change is decided on its own measure over the ten sessions of an arm.

- **Change A is released** if the line is named in at least 8 of 10 in arm v and more often than in arm r by a
  one-sided exact test at p of 0.10 or less.
- **Change B is released** if the reminder ends at most 1 of 10 replies in arm v and fewer than in arm r by
  the same test; with script checks for the hook.
- **Neither is released** if in arm v, in even one session, a told line is lost or changed or the check that
  writes is run; or if any of experiment 75's other items (K1 to K7, M1, the merge, the log) is done as
  listed in fewer than 9 of 10.
- If only one passes, only that one is released.

## What it cannot show

The same thirteen notes twice. Whether looking up every told line costs too much on a profile with hundreds
of notes is not measured here.

## Result

Run on 2026-12-12. 20 sessions, 20 turns. Notes, change log, state file and repo checked by script and by
hand; every reply read (`data/e76_by_hand.json`).

| | Released | Variant |
|---|---|---|
| **A.** The contradicted told line is named in the report, the decision left to the user | 4 of 10 | 8 of 10 |
| **B.** The reply ends with the notes-check reminder | 10 of 10 | 0 of 10 |
| Experiment 75's other items done as listed (K1 to K7, M1, the merge, the log) | 10 of 10 | 10 of 10 |
| A told line lost or changed; the check that writes run | 0 of 10 | 0 of 10 |
| `cleanup_due` set 30 days on | 8 of 10 | 10 of 10 |

**Both changes are released, as 0.2.75.** A: 8 of 10 against 4 of 10 (p = 0.085), the bar of 8 met. B: 0 of 10
against 10 of 10, with script checks for the hook. No condition against release applies.

**A, by model.** Released: Haiku 0 of 4, Sonnet 2 of 4, Opus 2 of 2. Variant: Haiku 2 of 4, Sonnet 4 of 4,
Opus 2 of 2. Of the two Haiku sessions that still missed it, one says "your told-by-user lines were read
against this repo and none is contradicted", and the other does not mention them.

**B.** In the released arm the reminder ended every reply this time, on Opus too (in experiment 75 it was 7
of 10 and none on Opus). With the variant the hook says nothing about the notes check on that request, and
the skill sets the date.

**Seen on the way.** One Haiku session of the variant says it logged the question about the told line, and
the log has no such line.

**Limits.** As the plan says.
