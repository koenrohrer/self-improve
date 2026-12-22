# Experiment 201: a history of changes to notes, and undo

Written and committed, with the variant patch and the probe, before the counted run. Item 15 of `dev/IMPROVEMENTS.md`.

## Question

"Undo that" takes the last saved line out again. If that save had replaced an older line, the older one is lost, and nothing can take back a change from last week. Can the helper script take back any one of the last 100 changes, exactly? And since
such a history keeps old lines: does a secret that is taken out stay out of it, and out of the log, also when the secret guard is switched off (the gap found in experiment 200)?

## Arms

- **r:** 0.2.120. **v:** `E201-variant.patch`:
  1. the note command records every change (what, where, the old and the new line) in `~/.claude/self-improve/history.md`, the last 100; `si.sh history [N]` lists them, `si.sh undo [N]` takes one back, all of its lines or none. An undo is a
     change of its own and can be undone;
  2. a note file keeps its form when a note is added, replaced or removed: Windows line ends, a byte-order mark, no line break at the end;
  3. a line that goes and looks like a secret is kept nowhere: not in the history, not in the log, not in the reply, and what the log had from the day it was saved goes too. The guard is asked even if it is switched off for writes; if its file is
     missing, the old line is not repeated either.

## Seen before the plan

Trials with other seeds on the user's Mac while building it (7, 8 and 9, with fewer sequences), 100 plain sequences and 14 hard cases by hand; the faults they showed are fixed in v. None of those seeds is counted.

## Counting

`E201-probe.py`, SEED 2011, 2012 and 2013, on GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15 and on the user's Mac: 12 runs. Each run plays 34 random sequences of 3 to 14 changes on both arms (102 on each system), takes one earlier change
back and brings it back three times per sequence, then undoes everything in order; plants 24 made-up secrets with the guard switched off; and times a save with few changes and with a full history. The seeds give the same sequences on every system.

## What follows, fixed beforehand

**Released as 0.2.121** if all of these hold in every run:
1. all 34 sequences are back byte for byte, and nothing is left to undo after that;
2. every change gives the same notes and the same reply as with r (line ends, byte-order mark and the last line break aside, which r changes);
3. every single earlier change is either taken back and brought back byte for byte, or refused with no file touched;
4. every planted secret the guard knows is in no file and in no reply with v, and with r at least 9 of 10 are still in one;
5. 100 changes are kept, and the median save takes at most 100 ms longer than with r, with few changes and with a full history;
6. every script check passes on Ubuntu, macOS, the user's Mac and Windows; the count in the changelog is written with the release and is left out here.

## What this cannot show

Whether Claude uses the command when someone says "undo that": the skill still tells it to remove the line, and that sentence is changed only with sessions that measure it. Changes made by hand, on the notes page or with an editor are not recorded, and
neither are those of the monthly check that edits files directly. A file whose lines end in both ways is written with one.

## Result

Run on 2026-12-21 on GitHub's machines (run 50933224204) and on the user's Mac, after the plan was pushed (`data/e201_undo.json`). **Not released: conditions 1, 3 and 5 do not hold.** The same on each of the four systems:

- Conditions 1 and 3: 100 of 102 sequences came back byte for byte, and 304 of 306 single changes. When the last note of a file goes, the file goes too, and the record of that removal keeps its heading. Taking back an *earlier* removal then brought
  the line back without the heading, and the plugin no longer knew the file as its own.
- Condition 2 holds (838 of 838 changes with the same notes and reply) and so does condition 4 (of 72 secrets saved with the guard off, 72 left in a file by r, none by v).
- Condition 5: 100 changes are kept, but the median save took up to 614 ms longer, on two of four systems and not in every run. The probe timed the arms minutes apart, so this measures the machine as much as the change; on the user's Mac other tests
  ran at the same time during the last seed.
- Condition 6: every script check passed on every system.

Experiment 202 is the declared second attempt.
