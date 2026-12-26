# Experiment 364: an undo that is cut short can be finished (row 118)

`undo` takes back one line after the other, writes the notes file after each and the history only at the end. When it is stopped in between, some lines are gone and the history says that nothing was taken back. Every further undo of that change then answers that a line was changed or removed since, which isn't true. A session that ends, a computer that shuts down or the 5 seconds that a hook has can stop it.

## What changes

`variant.patch` and `checks.patch`, on the released 0.2.139 at `BASE_139`; in bash (`lib/history.sh`) and PowerShell (`win/si.ps1`).

- Undo works out everything in memory first: the check for secrets of every line that goes, then each file as it will be.
- It lays the new files and the new history beside the old ones, as `undo.0`, `undo.1` and `history.md.next`, and then a short list, `undo.to`: which file goes where, and which one goes away. With the last line of that list, "end", the undo holds. Then the files are moved into place, the history after them, and the list goes.
- When it was stopped, the next command that changes notes (a save, an undo, a sync, a copy of old notes) looks there first, right after it has the lock. Without a whole list nothing was done, and what lies there is thrown away. With it, the rest is brought to its end. The list goes only after the reply has been given.
- A plain "undo" that finds an undo to finish does only that. Its reply says that an undo that was cut short is finished now, names what was taken back, and that nothing older was. An undo with a number stays as it is.
- A file that was changed by hand after the stop stays as it is.

## Compared with smaller ways

- **Write the history after each line.** The moment between the two writes stays, only shorter, and every line costs one more write of the whole history.
- **Write each file once, and the history right after it.** This was the first idea. It is shorter than today, but a stop between the two still leaves the notes and the history apart. The list closes that gap.
- **Without the list,** the first file in place as the sign that the undo holds. This was built and tried first. The thread that joins the next version found that an undo over several files, stopped between two of them, then leaves the others for good, and "undo" says that nothing is left to take back.
- **A plain "undo" that finishes the stopped one and goes on.** The second form did that. The joining thread found that it took back one older note as well, and the reply named only that one. In the version before the change the same happens when the stop comes after the history was written.
- **Only say it better.** An undo that finds a line missing can't know whether another session removed it or a stopped undo did.

## Seen before the plan

- **The fault is in the version before the change too, and larger over several files.** On Linux, with the join before the release (`a16e4c12`): an undo of three topics under one number was stopped 42 times; 32 times a half stayed that the same undo could not finish. With the change 0 of 42.
- **The form of this plan, in bash on Linux,** one run with the sizes of the count (seed 61): 644 stops right before a single command, 48 while it writes and 72 at random moments left all or nothing over one file, could be finished, and undone in turn. Over three topics there were 190 stops; the next command, the same undo, a plain undo or a save, finished each. All 61 plain undos kept the older note. b left a half in 18 of 48 stops, and could not finish 12 of 12 over three topics.
- **Time on Linux:** one line takes 1.08 to 1.12 times as long, 60 lines 0.74 to 0.75 times.
- **Script checks on Linux:** `test_si.py` 1606 of 1606, `test_import.py` 235 of 235, `test_first_note.py` 157 of 157, `test_sync.py` 157 of 157 in its two halves. Without the change four of the six new checks in `test_si.py` failed when five were there; the one for the plain undo fails with the second form. The sixth asks that looking at the history leaves an undo under way alone. For the new checks in `test_windows.py` that was not tried.
- **The second form, on GitHub's machines,** run 51998266190, seed 36493: conditions 1, 3, 4 and 5 held in all six probe jobs, both PowerShells included. Four of 12 jobs failed, by faults of the tests: in PowerShell on Windows no random stop hit the version before while it wrote over three topics, so condition 2 showed nothing there, and a new script check planted a file without the plugin's mark, which the plugin rightly leaves alone. The probe now also stops right when the writing begins.
- **The form without the list, on GitHub's machines,** runs 51989276563 and 51992823233: over one file no stopped undo left a half, in bash on Windows, macOS and Linux and in PowerShell 5.1 and 7. Eight of the 17 jobs failed, by faults of the tests: a program that had ended by itself, a child that outlived its parent on macOS, files that PowerShell 7 keeps for itself, too few lines undone in the short runs, and new script checks that moved the change numbers a later check counts on. All are repaired. On macOS one of 72 random stops could not be judged for that reason.

- **The form of this plan, on GitHub's machines,** run 52001431067, seed 36494, on `a16e4c12`: all 12 jobs passed, six of the probe and six of the script checks (`test_windows.py` in five parts, `test_si.py` on macOS). Over one file no stop left a half, in bash on Windows, macOS and Linux and in PowerShell 5.1 and 7. Over three topics every stop was finished by the next command. One line took 1.02 to 1.08 times as long, 60 lines 0.68 to 0.85 times. The version before could not finish 6 to 12 of 12 stops over three topics.
- **Thinner in PowerShell:** a stop between two files was hit 9 times of 48 with PowerShell 7 on Linux, 2 of 48 with 5.1 and not once with 7 on Windows. A plain undo had something to finish 5 times, once, and not once. There the new checks in `test_windows.py` show it, which lay the files out as such a stop leaves them.

## The count

`run.yml` in this folder, once, on `koen/project-thread-9hm9ru`. b is the base, v is b with `variant.patch`; the run first checks that v is what lies on the branch. `probe.py` runs with seeds 36401 and 36402: bash on Windows (Git Bash), macOS and Linux, and the PowerShell part with 5.1 and 7 on Windows and 7 on Linux. The script checks run beside it on the same commit, every job of `checks.yml`, copied to `checks-364.yml` for that push.

## What follows, fixed beforehand

It passes when all of these hold on every system and with every seed. `probe.py` judges 1 to 6.

1. v: an undo is killed at random moments, shortly after it began to write, and in bash also right before single commands of the part that writes. The notes are as before or as after the undo, never in between. The same undo asked for again ends where one that was not stopped ends, byte for byte, history included. The undo of it gives back what was there.
2. b: the same kills leave a half at least once, and over three topics one that the same undo cannot finish.
3. Undo stays as exact as in experiment 202: in random series of saves, corrections, removals, undos and undos of a number, every reply and every byte in the home and the repo is the same in b and v.
4. A change of three topics under one number, one of whose files goes away, stopped in the same ways: the next command finishes it. After the same undo everything is as after one that was not stopped, history included, and the undo of it gives all back. A plain undo, when the first had not given its reply, ends there too: the older note stays, and the reply names what was taken back. After a save either nothing or all of it was taken back, and the history says the same. In bash, a file changed by hand after the stop keeps those words.
5. The undo of one line takes at most 1.25 times as long, that of 60 lines at most 1.05 times, as the median of pairs that start with b and v by turns.
6. Enough was seen: 3 undos stopped before and 3 after the change took effect, 20 lines undone, 3 undos refused, 20 saves, 60 stops before a single command in bash and 3 that left several topics half done on the disk, 20 stops shortly after the writing began, 3 saves and 3 plain undos right after a stop, and each kind of change. If only this fails, the run counts for nothing, and a new seed needs a new plan.
7. Every job of the script checks passes, except `docs`, which may fail by the number of checks in the changelog only. A crash of Git Bash itself (row 104) is excused once: only when a failed check of `test_sync.py` prints `no answer, exit code 2147483652`. That job is run again whole, once, and then has to pass.

If one fails, 364 is not released and row 118 stays a named limit. It is judged once. A job that GitHub ends for a reason of its own is run again with the same seed.

When it passes, the entry of row 118 in `docs/limits.md` says from which version on it is repaired, and names what stays open below.

## Not tested, and what stays open

- **Until the next command that changes notes,** a stop between two files leaves a half on the disk, and a new session loads that. "Show the history of my notes" does not list the undo yet.
- **Stopped after its reply, or in PowerShell just before it,** when the list is gone already: a plain "undo" then takes back the next older change, as any second undo does. In bash the user has seen the reply by then.
- **The change log** has no line for an undo that a later command finished.
- **A file changed by hand after such a stop** stays as it is, so its lines are not taken back, though the history says so.
- **A notes file on another drive, or in PowerShell behind a link:** the move is a copy there, and a stop during it can leave part of a file.
- **An undo longer than 5 seconds from the notes page** now does nothing instead of a half. Pasting it again does not help; asking for the undo in the chat does. By reading, not played through the hook.
- **An undo that an older version left halfway** is not mended.
- A computer that loses power: what the system had not written to the disk yet can be lost. The probe only ends programs.
- A user's own Windows computer.
