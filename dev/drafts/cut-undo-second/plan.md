# Experiment 371: an undo that is cut short can be finished, second and last try (row 118)

364 (`dev/drafts/cut-undo/plan.md`) was counted once on 2026-12-28 and did not pass. Its probe held in all 12 jobs; one of its new script checks failed on Windows, because the check itself was wrong there. This is the second try, with a number, a plan and seeds of its own. **It is the last: if it fails, the idea is dropped and row 118 stays a known limit.** No limit of 364 is changed.

## What changes

`variant.patch` and `checks.patch`, on the released 0.2.140 at `137c48fd127fa5755cb3312405e6afdb0defccb5`; in bash (`lib/history.sh`) and PowerShell (`win/si.ps1`). What the change does, and which smaller ways it was compared with, stands in the plan of 364 and is the same here.

**The patch is not that of 364, byte for byte.** 0.2.140 has other changes in the same places, so it had to be fitted:

- **360:** the sentence on what goes from the user's other computers is kept in the list `undo.to` like the rest of the reply. So it is also said when a later command finishes the undo.
- **A topic that lies in both notes folders** is made one file after a stopped undo was finished, and before the new one is worked out.
- In PowerShell, `lib/note.sh`, `old-notes.sh`, `sync.sh` and `si.sh` the lines of 364 went in as they were.

**The checks:** the one that failed holds the file with a shell function instead of a program in front of the `PATH`, which Git Bash puts its own folder ahead of. One is new: with sync on, an undo that is killed and finished later still has that sentence. It fails when the sentence is not in the list.

**The probe is that of 364, and asks for more:** its random series (condition 3) now also have sync switched on with wordings that sync does not share, notes that go on in an indented line (366), and a topic in both notes folders. No sync runs beside them.

## Seen before the plan

- **On Linux, on the join of 0.2.140** (`f53a3b35`), bash: the probe held all conditions with seeds 81 and 82. One line took 1.11 times as long, 60 lines 0.72 and 0.74 times. `test_si.py` 1646 of 1646, `test_sync.py` 165, `test_import.py` 237, `test_config_dir.py` 135.
- **A trial on GitHub's machines,** runs 52356214037 (probe) and 52356213790 (script checks), seed 37181, on `f53a3b35`: all script checks passed on every system, `docs` but for the number in the changelog. On Windows that is every job, in Git Bash and both PowerShells, with the corrected check and the new one; this is what 364 had left out. The probe held conditions 1 to 5 and 7 in all six jobs, and condition 6 in the four on Windows and with PowerShell on Linux.
- **What that trial corrected in the probe:** in bash on Linux and macOS only 2 undos told of the other computers, where 3 are asked for. Which series have sync on was drawn by chance, and in ask mode the corrections before such an undo are refused. Now every second series has sync on, in automatic mode, and every system runs 16 series. In 12 more seeds on Linux, the series alone: 8 to 11 such undos, 13 to 22 undone lines beside a note that goes on in an indented line, 55 to 123 undone lines in all, no difference between b and v.
- **The probe of this plan, on GitHub's machines,** run 52363324809, seed 37182, on `f53a3b35`: all conditions held in all six jobs. One line took 1.02 to 1.10 times as long, 60 lines 0.65 to 0.87 times. In bash 8 to 10 undos told of the other computers, and 70 to 98 lines were undone in each job. b could not finish 6 to 12 of 12 stops over three topics. In both PowerShells on Windows 12 undos were stopped between two files, and the next undo finished each.
- **On the released 0.2.140,** the base, in bash on Linux only: the probe held all conditions with seed 83, `test_si.py` 1646 of 1646. Between the join of the trials and the release only `lib/page-edit.sh` changed in four lines, and the version numbers.

## The count

`run.yml` in this folder, once, on `koen/project-thread-9hm9ru`. b is the base, v is b with `variant.patch`; the run first checks that v is what lies on the branch. `probe.py` runs with seeds 37101 and 37102: bash on Windows (Git Bash), macOS and Linux, and the PowerShell part with 5.1 and 7 on Windows and 7 on Linux. The script checks run beside it on the same commit, every job of `checks.yml`, copied to `checks-371.yml` for that push.

## What follows, fixed beforehand

It passes when all of these hold on every system and with every seed. `probe.py` judges 1 to 7.

1. v: an undo is killed at random moments, shortly after it began to write, and in bash also right before single commands of the part that writes. The notes are as before or as after the undo, never in between. The same undo asked for again ends where one that was not stopped ends, byte for byte, history included. The undo of it gives back what was there.
2. b: the same kills leave a half at least once, and over three topics one that the same undo cannot finish.
3. Undo stays as exact as in experiment 202: in random series of saves, corrections, removals, undos and undos of a number, every reply and every byte in the home and the repo is the same in b and v. The series have sync on in part of them, notes that go on in an indented line, and topics in both notes folders.
4. A change of three topics under one number, one of whose files goes away, stopped in the same ways: the next command finishes it. After the same undo everything is as after one that was not stopped, history included, and the undo of it gives all back. A plain undo, when the first had not given its reply, ends there too: the older note stays, and the reply names what was taken back. After a save either nothing or all of it was taken back, and the history says the same. In bash, a file changed by hand after the stop keeps those words.
5. The undo of one line takes at most 1.25 times as long, that of 60 lines at most 1.05 times, as the median of pairs that start with b and v by turns.
6. Enough was seen: 3 undos stopped before and 3 after the change took effect, 20 lines undone, 3 undos refused, 20 saves, 3 lines undone in a series with a note that goes on in an indented line, in bash 3 undos that tell what goes from the other computers, 20 stops shortly after the writing began, 60 stops before a single command in bash, 3 saves and 3 plain undos right after a stop, and each kind of change. Stops over three topics that left a half on the disk: 3 in bash, and 3 in PowerShell 5.1 and 3 in 7 on Windows, where they are forced. With PowerShell 7 on Linux none is asked for, since nothing there can force one. If only this fails, the run counts for nothing, and a new seed needs a new plan.
7. One of three files can't be written (on Windows another program holds it open; elsewhere `mv` and `rm` fail for it). When it is the first one, nothing changes at all, and the reply does not claim an undo. Otherwise the reply names the file that waits. While it waits, neither a plain undo nor one with a number changes anything, a save to another topic works, and one to that file is refused. Once it is free, a plain undo finishes the first one, says so, and takes back nothing older. This was seen with other files in place already 3 times or more. Not with PowerShell on Linux: the probe has no way to hold a file there, and the plugin uses bash on Linux.
8. Every job of the script checks passes, except `docs`, which may fail by the number of checks in the changelog only. A crash of Git Bash itself (row 104) is excused once: only when a failed check of `test_sync.py` prints `no answer, exit code 2147483652`. That job is run again whole, once, and then has to pass.

If one fails, 371 is not released, row 118 stays a named limit, and there is no third try. It is judged once. A job that GitHub ends for a reason of its own is run again with the same seed.

When it passes, `limits.patch` changes the entry of row 118 in `docs/limits.md`: from which version on it is repaired, and what stays open. When the version it goes into has other changes in undo, the probe and every script check run once more on the joined commit, with new seeds written down before and the same limits.

## Not tested, and what stays open

- **Until the next command that changes notes,** a stop between two files leaves a half on the disk, and a new session loads that. "Show the history of my notes" does not list the undo yet.
- **Stopped after its reply, or in PowerShell just before it,** when the list is gone already: a plain "undo" then takes back the next older change, as any second undo does. The reply was printed by then in bash, but perhaps nobody saw it.
- **A save, a sync or a copy that finishes a stopped undo** says only what it did itself, nothing about the undo.
- **A file that waits and is deleted by hand** comes back as the undo would have left it.
- **The change log** has no line for an undo that a later command finished.
- **A file changed by hand after such a stop** stays as it is, so its lines are not taken back, though the history says so.
- **A notes file on another drive, or in PowerShell behind a link:** the move is a copy there, and a stop during it can leave part of a file.
- **An undo longer than 5 seconds from the notes page** now does nothing instead of a half. Pasting it again does not help; asking for the undo in the chat does. By reading, not played through the hook.
- **An undo that an older version left halfway** is not mended.
- A computer that loses power: what the system had not written to the disk yet can be lost. The probe only ends programs.
- A user's own Windows computer.

## Result

**Not passed, by condition 1.** Counted once on 2026-12-28 at `6d720c99`, runs 52369847236 (`probe.py`) and 52369847339 (script checks), seeds 37101 and 37102. So 371 is not released, the idea is dropped, and row 118 stays a named limit. Nothing was run again, and no limit was changed.

- **What failed:** one stop in the job `probes (windows-2025, 5.1, 37102)`. In series 37102007 an undo in PowerShell 5.1 was killed 0.008 s after it began to write. Afterwards the repo's `CLAUDE.local.md` was missing or empty as a whole; the probe leaves such a file out of its list, so its log can't say which. 4 notes were gone: the 2 that were being undone and 2 that nobody had asked about. `rules/aa.md` was not touched.
- **Everything else held:** the other 11 jobs of the probe in full, and conditions 2 to 7 in this one too. The script checks passed, except `docs` by the number of checks in the changelog, which the plan allows.

| Seeds 37101 and 37102 | time of one line in v (limit 1.25) | of 60 lines (limit 1.05) |
|---|---|---|
| bash, Linux | 1.07, 1.07 | 0.71, 0.74 |
| bash, macOS | 1.12, 1.07 | 0.67, 0.72 |
| Git Bash, Windows | 1.06, 1.10 | 0.71, 0.69 |
| PowerShell 5.1, Windows | 1.07, 1.08 | 0.79, 0.81 |
| PowerShell 7, Windows | 1.04, 1.04 | 0.74, 0.73 |
| PowerShell 7, Linux | 1.02, 1.03 | 0.90, 0.91 |

Over three topics b left 5 to 12 of 12 undos stuck.

**The cause, looked for after the count and not part of it:** `[IO.File]::Replace`, with which PowerShell puts a new file in the place of the old one, takes the old one away first. A program that is ended in between leaves no file.

- Run 52377753189 repeated the undo of that series, stopped 5,499 times: 19 times it was neither as before nor as after. The next undo put the right file back in 19 of 19, from the copy that 371 keeps, but its reply said only that the change had been taken back already.
- Run 52378277319 stopped the **released 0.2.140** 2,807 times while it wrote. In 59 the notes file was missing: 22 of 932 saves, 18 of 1,005 corrections, 19 of 870 undos. Two further commands brought it back in none of the 59, but the old text stays beside it as `<name>~RF<number>.TMP` (run 52381842919). A bare loop of that call, without the plugin, left the file missing in 656 of 897 stops.
- So the gap is older than 371 and wider than undo. It is row 138 and gets an experiment of its own, 376. The stops were aimed at the moment of writing; they don't say how often it happens in daily use.
