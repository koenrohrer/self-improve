# Experiment 202: a history of changes to notes, and undo, second attempt

Written and committed, with the variant patch and the probe, before the counted run. The declared second attempt after experiment 201; item 15 of `dev/IMPROVEMENTS.md`.

## Question

As in 201: can the helper script take back any one of the last 100 changes to the notes, exactly, and does a secret that is taken out stay out of the history and the log, also with the secret guard switched off?

## Arms

- **r:** 0.2.120. **v:** `E202-variant.patch`, the variant of 201 with two corrections to undo (below):
  1. the note command records every change (what, where, the old and the new line) in `~/.claude/self-improve/history.md`, the last 100; `si.sh history [N]` lists them, `si.sh undo [N]` takes one back, all of its lines or none. An undo is a
     change of its own and can be undone;
  2. a note file keeps its form when a note is added, replaced or removed: Windows line ends, a byte-order mark, no line break at the end;
  3. a line that goes and looks like a secret is kept nowhere: not in the history, not in the log, not in the reply, and what the log had from the day it was saved goes too. The guard is asked even if it is switched off for writes; if its file is
     missing, the old line is not repeated either.

  The corrections: a note that comes back into a file that is gone gets the heading from the removal that took the file away, not counting changes that were themselves taken back; and if the file was deleted by hand, the usual heading.

## Seen before the plan

All counts of experiment 201. While correcting: seeds 31 to 36 and 41 to 45 on the user's Mac, 40 sequences each; the first six showed the second of the two faults, and after it was fixed seed 35 and seeds 41 to 45 came back whole. None of these is counted.

## Counting

`E202-probe.py`: 201's, but for the time of a save both arms take turns on the same machine at the same moment. SEED 2021, 2022 and 2023, on GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15 and on the user's Mac, where nothing else of ours runs
meanwhile: 12 runs, 102 sequences on each system.

## What follows, fixed beforehand

**Released as 0.2.121** if all of these hold in every run:
1. all 34 sequences are back byte for byte, and nothing is left to undo after that;
2. every change gives the same notes and the same reply as with r (line ends, byte-order mark and the last line break aside, which r changes);
3. every single earlier change is either taken back and brought back byte for byte, or refused with no file touched;
4. every planted secret the guard knows is in no file and in no reply with v, and with r at least 9 of 10 are still in one;
5. 100 changes are kept, and the median save takes at most 100 ms longer than with r, with few changes and with a full history, the two arms taking turns;
6. every script check passes on Ubuntu, macOS, the user's Mac and Windows; the count in the changelog is written with the release and is left out here.

## What this cannot show

Whether Claude uses the command when someone says "undo that": the skill still tells it to remove the line, and that sentence is changed only with sessions that measure it. Changes made by hand, on the notes page or with an editor are not recorded, and
neither are those of the monthly check that edits files directly. A file whose lines end in both ways is written with one.

## Result

Run on 2026-12-21 on GitHub's machines (run 50936007886) and on the user's Mac, after the plan was pushed (`data/e202_undo_second_attempt.json`). Per system: 102 of 102 sequences back byte for byte with 808 undos; 808 changes with the same notes and reply as r;
one earlier change taken back and brought back 264 times and refused 42 times, with no file touched; of 72 secrets saved with the guard off, 72 left in a file by r and none by v. The median save takes up to 60 ms longer, on Windows up to 65.
Script checks: 999 on Ubuntu, 992 with bash 3.2, 956 on Windows; the guard's 256 everywhere.

All six conditions hold: released as 0.2.121.
