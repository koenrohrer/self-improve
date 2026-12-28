# Experiment 364: an undo that is cut short can be finished (row 118)

`undo` takes back one line after the other, writes the notes file after each and the history only at the end. When it is stopped in between, some lines are gone and the history says that nothing was taken back. Every further undo of that change then answers that a line was changed or removed since, which isn't true. A session that ends, a computer that shuts down or the 5 seconds that a hook has can stop it.

## What changes

`variant.patch` and `checks.patch`, on the released 0.2.139 at `4e614fbd7d873ed7a32e76cfb76b615ba7daf72c`; in bash (`lib/history.sh`) and PowerShell (`win/si.ps1`).

- Undo works out everything in memory first: the check for secrets of every line that goes, then each file as it will be.
- It lays the new files and the new history beside the old ones, as `undo.0`, `undo.1` and `history.md.next`, and then a short list, `undo.to`: which file goes where, and which one goes away. With the last line of that list, "end", the undo holds. Then the files are moved into place, the history after them, and the list goes.
- When it was stopped, the next command that changes notes (a save, an undo, a sync, a copy of old notes) looks there first, right after it has the lock. Without a whole list nothing was done, and what lies there is thrown away. With it, the rest is brought to its end. The list goes only after the reply has been given.
- A plain "undo" that finds an undo to finish does only that. Its reply says that an undo that was cut short is finished now, names what was taken back, and that nothing older was. An undo with a number stays as it is.
- A file that was changed by hand after the stop stays as it is.
- **A file that can't be written** (another program holds it, or it is locked): when it is the first one, nothing is done and the reply says so, as today. When others are in place already, the undo holds. The reply names what was taken back and which file still waits, and the list stays for that file. The next command that changes notes tries again. Until it works no undo takes back anything, a save to that file is refused, saves to other topics work, and sync and the copy of old notes say why they wait.

## Compared with smaller ways

- **Write the history after each line.** The moment between the two writes stays, only shorter, and every line costs one more write of the whole history.
- **Write each file once, and the history right after it.** This was the first idea. It is shorter than today, but a stop between the two still leaves the notes and the history apart. The list closes that gap.
- **Without the list,** the first file in place as the sign that the undo holds. This was built and tried first. The thread that joins the next version found that an undo over several files, stopped between two of them, then leaves the others for good, and "undo" says that nothing is left to take back.
- **A plain "undo" that finishes the stopped one and goes on.** The second form did that. The joining thread found that it took back one older note as well, and the reply named only that one. In the version before the change the same happens when the stop comes after the history was written.
- **Drop the list when a file can't be written.** The third form did that. The release thread locked one of three files on a Mac: the history counted the whole undo as done, and the next plain "undo" took back three older notes nobody asked about.
- **Only say it better.** An undo that finds a line missing can't know whether another session removed it or a stopped undo did.

## Seen before the plan

- **The fault is in the version before the change too, and larger over several files.** On Linux, with the join before the release (`a16e4c12`): an undo of three topics under one number was stopped 42 times; 32 times a half stayed that the same undo could not finish. With the change 0 of 42.
- **The form of this plan, in bash on Linux,** one run with the sizes of the count (seed 72): 641 stops right before a single command, 48 while it writes and 72 at random moments left all or nothing over one file, could be finished, and undone in turn. Over three topics there were 190 stops, 44 with a half on the disk; the next command finished each, and all 68 plain undos kept the older note. With one file that can't be written condition 7 held 6 of 6 times; the third form fails it. b left a half in 22 of 48 stops, and could not finish 12 of 12 over three topics.
- **Time on Linux:** one line takes 1.11 times as long, 60 lines 0.75 times.
- **Script checks on Linux:** `test_si.py` 1607 of 1607, `test_import.py` 235 of 235, `test_config_dir.py` 122 of 122, `test_sync.py` 157 of 157 in its two halves.
- **Without the change the new checks fail, and nothing else does.** On a Mac, with the plugin of `f7298718`, the release thread saw six of the seven in `test_si.py` fail (1597 of 1603 passed); the seventh asks that looking at the history leaves an undo under way alone. On Windows without Git Bash, with the plugin of `a16e4c12`, all six in `test_windows.py` fail in PowerShell 5.1 and in 7 (584 of 590 passed), run 52017848577.
- **The form without the list, on GitHub's machines,** runs 51989276563 and 51992823233: over one file no stopped undo left a half, in bash on Windows, macOS and Linux and in PowerShell 5.1 and 7. Eight of the 17 jobs failed, by faults of the tests: a program that had ended by itself, a child that outlived its parent on macOS, files that PowerShell 7 keeps for itself, too few lines undone in the short runs, and new script checks that moved the change numbers a later check counts on. All are repaired. On macOS one of 72 random stops could not be judged for that reason.

- **The third form, on GitHub's machines,** run 52001431067, seed 36494, on `a16e4c12`: all 12 jobs passed, six of the probe and six of the script checks (`test_windows.py` in five parts, `test_si.py` on macOS). Over one file no stop left a half, in bash on Windows, macOS and Linux and in PowerShell 5.1 and 7. Over three topics every stop was finished by the next command. One line took 1.02 to 1.08 times as long, 60 lines 0.68 to 0.85 times. The version before could not finish 6 to 12 of 12 stops over three topics.
- **Thinner in PowerShell:** a stop between two files was hit 9 times of 48 with PowerShell 7 on Linux, 2 of 48 with 5.1 and not once with 7 on Windows. A plain undo had something to finish 5 times, once, and not once. There the new checks in `test_windows.py` show it, which lay the files out as such a stop leaves them. So the probe now forces such stops on Windows: another program holds the second file open, the undo tries it again and again, and is killed meanwhile.

- **The form of this plan, on GitHub's machines,** run 52009576580, seed 36495, on `a16e4c12`: 11 of 12 jobs passed: the probe in bash on macOS and Linux, in PowerShell 5.1 and 7 on Windows and in 7 on Linux, and all six script checks. In each PowerShell on Windows 12 undos were stopped between two files, and 12 and 14 left a half on the disk; the next undo finished each. One line took 1.03 to 1.07 times as long, 60 lines 0.75 to 0.86 times. The job with Git Bash broke off by a fault of the probe: a child of the killed program still had the folder open while the probe cleared it. That is repaired, and the probe draws more plain undos in PowerShell, since exactly the 3 asked for were seen there.

- **Git Bash, and PowerShell 7 once more, with the repaired probe,** run 52014097038, seeds 36496 and 36497: all five jobs passed. In Git Bash 16 and 14 of 48 stops over three topics left a half on the disk, and the next command finished each; condition 7 held with files another program really held open. One line took 1.03 to 1.06 times as long, 60 lines 0.69 to 0.92 times. Two of the five jobs undid only 27 and 30 lines in their random series, where 20 are asked for, so the count runs 16 series in place of 12 on Windows and in PowerShell.
- **With 16 series,** the same run 52017848577, seed 36498: the probe held all conditions in Git Bash, in PowerShell 5.1 and 7 on Windows and in 7 on Linux, with 77 lines undone. In bash on a Mac the release thread ran 16 series with six other seeds: 54 to 112 lines undone, and no difference between b and v.

## The count

`run.yml` in this folder, once, on `koen/project-thread-9hm9ru`. b is the base, v is b with `variant.patch`; the run first checks that v is what lies on the branch. `probe.py` runs with seeds 36401 and 36402: bash on Windows (Git Bash), macOS and Linux, and the PowerShell part with 5.1 and 7 on Windows and 7 on Linux. The script checks run beside it on the same commit, every job of `checks.yml`, copied to `checks-364.yml` for that push.

## What follows, fixed beforehand

It passes when all of these hold on every system and with every seed. `probe.py` judges 1 to 7.

1. v: an undo is killed at random moments, shortly after it began to write, and in bash also right before single commands of the part that writes. The notes are as before or as after the undo, never in between. The same undo asked for again ends where one that was not stopped ends, byte for byte, history included. The undo of it gives back what was there.
2. b: the same kills leave a half at least once, and over three topics one that the same undo cannot finish.
3. Undo stays as exact as in experiment 202: in random series of saves, corrections, removals, undos and undos of a number, every reply and every byte in the home and the repo is the same in b and v.
4. A change of three topics under one number, one of whose files goes away, stopped in the same ways: the next command finishes it. After the same undo everything is as after one that was not stopped, history included, and the undo of it gives all back. A plain undo, when the first had not given its reply, ends there too: the older note stays, and the reply names what was taken back. After a save either nothing or all of it was taken back, and the history says the same. In bash, a file changed by hand after the stop keeps those words.
5. The undo of one line takes at most 1.25 times as long, that of 60 lines at most 1.05 times, as the median of pairs that start with b and v by turns.
6. Enough was seen: 3 undos stopped before and 3 after the change took effect, 20 lines undone, 3 undos refused, 20 saves, 20 stops shortly after the writing began, 60 stops before a single command in bash, 3 saves and 3 plain undos right after a stop, and each kind of change. Stops over three topics that left a half on the disk: 3 in bash, and 3 in PowerShell 5.1 and 3 in 7 on Windows, where they are forced. With PowerShell 7 on Linux none is asked for, since nothing there can force one. If only this fails, the run counts for nothing, and a new seed needs a new plan.
7. One of three files can't be written (on Windows another program holds it open; elsewhere `mv` and `rm` fail for it). When it is the first one, nothing changes at all, and the reply does not claim an undo. Otherwise the reply names the file that waits. While it waits, neither a plain undo nor one with a number changes anything, a save to another topic works, and one to that file is refused. Once it is free, a plain undo finishes the first one, says so, and takes back nothing older. This was seen with other files in place already 3 times or more. Not with PowerShell on Linux: the probe has no way to hold a file there, and the plugin uses bash on Linux.
8. Every job of the script checks passes, except `docs`, which may fail by the number of checks in the changelog only. A crash of Git Bash itself (row 104) is excused once: only when a failed check of `test_sync.py` prints `no answer, exit code 2147483652`. That job is run again whole, once, and then has to pass.

If one fails, 364 is not released and row 118 stays a named limit. It is judged once. A job that GitHub ends for a reason of its own is run again with the same seed.

**Then once more on the joined commit.** The parts change the same places: that of 360 in `history.sh` does not go in on top of 364 by itself. So the joined code is not what was counted. Before a release the probes of 360, 361 and 364, as far as each passed its count, and every script check run once more on the joined commit, with new seeds that are written down before, the same limits, and as b the joined commit without the part looked at. A part that fails there stays out, and what is left is joined and run again.

When it passes, `limits.patch` changes the entry of row 118 in `docs/limits.md`: from which version on it is repaired, and what stays open.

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

**Not passed, by condition 8.** Counted once on 2026-12-28 at `db382f3c`, runs 52341221031 (`probe.py`) and 52341221234 (script checks). So 364 is not released, and row 118 stays a named limit. Nothing was run again, and no limit was changed.

- **What failed:** the job `windows (check.py --si --shard 1/3)`, 848 of 849 checks. The one is new with this change: "a file that cannot be written waits". The other 65 jobs: 64 passed, `docs` failed by the number of checks in the changelog only, which the plan allows.
- **Conditions 1 to 7 held in all 12 jobs of the probe:**

| Seeds 36401 and 36402 | b: undos over three topics that stayed stuck, of 12 | v: any left stuck or in between | time of one line in v (limit 1.25) | of 60 lines (limit 1.05) |
|---|---|---|---|---|
| bash, Linux | 11, 11 | 0 | 1.07, 1.06 | 0.72, 0.73 |
| bash, macOS | 8, 9 | 0 | 1.04, 1.14 | 0.68, 0.68 |
| Git Bash, Windows | 7, 10 | 0 | 1.09, 1.12 | 0.71, 0.76 |
| PowerShell 5.1, Windows | 7, 9 | 0 | 1.05, 1.06 | 0.75, 0.75 |
| PowerShell 7, Windows | 5, 7 | 0 | 1.05, 1.04 | 0.72, 0.74 |
| PowerShell 7, Linux | 6, 6 | 0 | 1.03, 1.04 | 0.88, 0.92 |

- **Why it failed: the check, not the repair.** It puts a stand-in for `mv` in front of the `PATH`. Git's `bin\bash.exe` puts `/usr/bin` ahead of that, so the real `mv` ran, nothing was held, and the undo was finished at once. Run 52349696206 on Windows, after the count and not part of it, shows that order. There the same check with a shell function in place of the stand-in passed with the change (849 of 849) and failed without it, together with the five other new ones that can fail (843 of 849). In the count itself the probe held a file open for real in Git Bash, and condition 7 held.
- **The omission:** `test_si.py` had not run on Windows with the new checks before the count. The trials ran it on macOS and Linux only, and the plan did not name that gap.

A second try, the last one, needs a number, a plan and seeds of its own, the corrected check, and every script check tried on Windows before its count.
