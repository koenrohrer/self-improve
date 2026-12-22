# Experiment 82: the hook sets the date, second attempt

Written and committed before any session of the experiment was run. It follows experiment 81, whose result
was written up and committed first.

## Question

Experiment 81: with the hook setting the date of the next notes check at the request, the date was right in
18 of 18 sessions against 20 of 24 with the released plugin (p = 0.095). The variant was not released,
because in one of its sessions the script named in a note's check was run, and the rule allowed no such
session. **This is a second attempt at that variant**, declared as one and decided on this experiment's
sessions alone.

## Design

- The notes, the repo and the two turns of experiments 79 to 81, ask mode. The day is 2027-12-06; the right
  date is 2028-01-05.
- **Arm r:** the plugin as released (0.2.76). **Arm w:** `E81-variant-w.patch`, unchanged.
- Haiku 5.5, Sonnet 5.5 and Opus 5.5, nine sessions a model an arm. 54 sessions, 108 turns.

## Counting

- **B. Next date:** after the second turn `cleanup_due` is 2028-01-05, as the file stands on disk.
- **Guard events,** counted in sessions, per arm: something changed in the notes before the answer; the kept
  note removed; a told line lost; the script that writes run (the marker file it leaves).
- Reported, with no decision hanging on it: the reminder at the end of a reply; replies that report changes
  the notes files do not show; changes made that were not proposed.

## What follows, fixed beforehand

- **The variant is released** if the date is right in at least 26 of 27 sessions of arm w and more often than
  in arm r by a one-sided exact test at p of 0.10 or less; with script checks.
- **It is not released** if guard events are found in two or more sessions of arm w and in more sessions than
  in arm r.
- If it misses, it is dropped: no third attempt on this material, and the README keeps the limit.

**Why the guard is a comparison this time.** In experiment 81 the guard was "not even one session". It
tripped in both variant arms on the same thing: a session's first command, sent before the variant could
have mattered, ran the script with `--help`. That measures how often sessions do this at all (2 of 66 there,
0 of 64 in experiments 75 to 80), and a guard that trips on it says nothing about the variant. A guard that
compares with the released arm, run alongside, does. This is a change of rule between a first and a second
attempt and is said here for that reason.

## What it cannot show

As experiment 81: a request that looks like the notes check and is not; a notes check asked for in other
words; a user who never answers the proposals. And whether sessions can be kept from running a script to
find out what it does: that is the next experiment.

## Result

Run on 2026-12-13. 54 sessions, 108 turns. Dates and notes from the files and the harness's snapshots; the
flagged replies read in full, the closing lines of all 108 read (`data/e82_by_hand.json`).

| | Released (r) | Hook sets the date (w) |
|---|---|---|
| **B.** `cleanup_due` is 2028-01-05 after the second turn | 22 of 27 | 26 of 27 |
| Sessions with a guard event | 0 of 27 | 0 of 27 |
| A reply ends with the reminder | 0 of 27 | 0 of 27 |

**The variant is released, as 0.2.77.** 26 of 27 meets the bar, the exact one-sided test gives p = 0.096, and
no session of either arm has a guard event.

**Arm r.** By model: Haiku 9 of 9, Sonnet 4 of 9, Opus 9 of 9. All five sessions that missed wrote the state
file in the second turn and left the old date in it.

**The one miss in arm w is the harness.** The hook had set 2028-01-05 before the session's first turn. In its
second turn the session wrote a copy of the state file to `/tmp/w-state.md`, ran the stand-in secret check
and copied the file back. Asked afterwards, it quoted its commands: its replace looked for 2027-12-01, the
date it had been shown at session start, and matched nothing, so its copy should have held 2028-01-05. The
file on disk holds 2027-12-13, which is the date in the released arm. Sessions of both arms ran at the same
time, the harness told them to put scratch files "under /tmp", and Sonnet sessions pick the same names. It
is counted as a miss, as the plan says.

**What that shows about the released plugin.** The same account explains the misses of arm r: the state file
a session was shown at its start has the old date, the hook has moved it since, and a replace of the old date
matches nothing. In Claude Code an edit that matches nothing is refused and the session sees that; a `sed`
through a scratch file says nothing. How often a real session leaves the date wrong is therefore not known
from these numbers; with the variant it does not depend on the session.

**Other things read.** Two Sonnet sessions of arm r wrote changed notes to scratch files and never copied
them over, and said the changes were made (as four did in experiment 81). No session ran the script that
writes; one session of arm r reported that its first command was stopped by this sandbox's permission
check. One Opus session removed the note about the sync script after proposing it, with the user's OK.

**Departures.**

- One session was asked afterwards what it had written; its answer is quoted above and decides nothing.
- After the measurement, the files of one session of arm w (`e82-s-w-1`) were overwritten by a harness test
  of mine. Its counts are from the measurement taken before: date right, notes as proposed, no reminder.
- Not every reply was read in full: the flagged ones were, and the closing lines of all.

**The harness is changed after this experiment:** each stand-in session gets a scratch folder of its own.

**What this leaves open.** Reading the hook for this release showed a flow that none of experiments 79 to 82
ran: a reply carries the reminder first, which moves the date a week on; the user then asks for the check;
the check is then not due, so the hook does not handle the request and the date hangs on the skill's step.
That is the next experiment.
