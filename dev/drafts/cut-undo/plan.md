# Experiment 364: an undo that is cut short can be finished (row 118)

`undo` takes back one line after the other, writes the notes file after each and the history only at the end. When it is stopped in between, some lines are gone and the history says that nothing was taken back. Every further undo of that change then answers that a line was changed or removed since, which isn't true. A session that ends, a computer that shuts down or the 5 seconds that a hook has can stop it.

## What changes

`variant.patch` and `checks.patch`, on the released 0.2.139 at `BASE_139`; in bash (`lib/history.sh`) and PowerShell (`win/si.ps1`).

- Undo works out everything in memory first: the check for secrets of every line that goes, then each file as it will be.
- It writes the new files and the new history beside the old ones, as `undo.0`, `undo.1` and `history.md.next`. Then it moves the files into place, and the history right behind them.
- When it was stopped, the next command that holds the lock sees it. While `undo.0` still waits, nothing was done, and what lies there is thrown away. When it is in place, the undo was done, and the new history takes effect.

## Compared with smaller ways

- **Write the history after each line.** The moment between the two writes stays, only shorter, and every line costs one more write of the whole history.
- **Write each file once, and the history right after it.** This was the first idea. It is shorter than today, but a stop between the two still leaves the notes and the history apart. The two names beside the files close that gap, for about ten lines more.
- **Only say it better.** An undo that finds a line missing can't know whether another session removed it or a stopped undo did.

## Seen before the plan

- **On Linux, in bash,** with the join before the release (`a16e4c12`): the last form was stopped at about 600 places, most of them right before a single command while it writes, and left all or nothing each time; it could be finished, and undone in turn. The version before left a half in 9 or 10 of 24 stops.
- **A fault of its own, found by the probe and repaired:** with a notes file that is a link, lines could come back twice. The link is now followed first, and one move does the rest.
- **Time on Linux:** one line takes 1.07 to 1.13 times as long, 60 lines 0.70 to 0.76 times.
- `test_si.py` passed 1604 of 1604. Without the change three of its four new checks fail; the fourth asks that nothing is left lying there.
- `E202-probe.py`, the test of experiment 202, one run: 20 of 20 sequences back byte for byte, 178 of 178 replies the same.

- **On GitHub's machines,** run 51989276563, seed 36491, on `a16e4c12`. In every job where the probe came to its end no stopped undo left a half, and all could be finished and undone: bash on Linux (587 stops) and Windows (178), PowerShell 5.1 and 7 on Windows and 7 on Linux (36 each). The version before left a half in 13 of 48, 9 of 24, 4 of 24, 2 of 24 and 4 of 24 stops. One line took 1.01 to 1.11 times as long, 60 lines 0.63 to 0.88 times.
- **Five of its 12 jobs failed, by faults of the tests:** on macOS the probe could not kill a program that had ended by itself; with PowerShell 7 it compared a file that PowerShell keeps for its own start; and the new script checks moved the change numbers that a later check without Git Bash counts on. These are repaired, the plugin is unchanged. PowerShell also gets more stops now, since 2 halves of 24 was close to none.

TRIAL364B: the second trial, of what failed, comes here.

## The count

`run.yml` in this folder, once, on `koen/project-thread-9hm9ru`. b is the base, v is b with `variant.patch`; the run first checks that v is what lies on the branch. `probe.py` runs with seeds 36401 and 36402: bash on Windows (Git Bash), macOS and Linux, and the PowerShell part with 5.1 and 7 on Windows and 7 on Linux. The script checks run beside it on the same commit, every job of `checks.yml`, copied to `checks-364.yml` for that push.

## What follows, fixed beforehand

It passes when all of these hold on every system and with every seed. `probe.py` judges 1 to 6.

1. v: an undo is killed at random moments, and in bash also right before single commands of the part that writes. The notes are as before or as after the undo, never in between. The same undo asked for again ends where one that was not stopped ends, byte for byte, history included. The undo of it gives back what was there.
2. b: the same kills leave a half at least once.
3. Undo stays as exact as in experiment 202: in random series of saves, corrections, removals, undos and undos of a number, every reply and every byte in the home and the repo is the same in b and v.
4. A change of two topics under one number: it goes whole when it is not stopped. Stopped while it writes, no command after it fails.
5. The undo of one line takes at most 1.25 times as long, that of 60 lines at most 1.05 times, as the median of pairs that start with b and v by turns.
6. Enough was seen: 3 undos stopped before and 3 after the change took effect, 20 lines undone, 3 undos refused, 20 saves, 60 stops before a single command in bash, and each kind of change. If only this fails, the run counts for nothing, and a new seed needs a new plan.
7. Every job of the script checks passes, except `docs`, which may fail by the number of checks in the changelog only. A crash of Git Bash itself (row 104) is excused once: only when a failed check of `test_sync.py` prints `no answer, exit code 2147483652`. That job is run again whole, once, and then has to pass.

If one fails, 364 is not released and row 118 stays a named limit. It is judged once. A job that GitHub ends for a reason of its own is run again with the same seed.

When it passes, the entry of row 118 in `docs/limits.md` says from which version on it is repaired, and names what stays open below.

## Not tested, and what stays open

- **A change of several topics under one number,** which only the copy of a moved settings folder makes: stopped between two files, some topics are taken back and the others are not, and the history says that all were. Undoing the undo then finds lines missing.
- **A notes file on another drive, or in PowerShell behind a link:** the move is a copy there, and a stop during it can leave part of a file.
- **An undo longer than 5 seconds from the notes page** now does nothing instead of a half. Pasting it again does not help; asking for the undo in the chat does. By reading, not played through the hook.
- **An undo that an older version left halfway** is not mended.
- A computer that loses power: what the system had not written to the disk yet can be lost. The probe only ends programs.
- A user's own Windows computer.
