# Experiment 376: on Windows a write that is ended leaves the old notes file or the new one (row 138)

On Windows without Git Bash the plugin's PowerShell part puts a new notes file in place with `[IO.File]::Replace`. That call moves the old file away first. A command that is ended in that moment leaves no file, and the next save says "Saved" and starts a new one with only the new line.

## Seen before the plan

- **The released 0.2.140 loses files this way** (run 52378277319, PowerShell 5.1 and 7): 59 of 2,807 commands that were ended while they wrote. The stops were aimed at that moment, so this says that it can happen, not how often.
- **The old text stays on the disk** as `<name>~RF<number>.TMP` in the same folder (run 52381842919): in every lost file whose folder was listed, five commands and the bare calls. How to get it back stands in `docs/limits.md`.
- **Three ways to replace a file, ended at random,** without the plugin (same run): `Replace` left no file in 176 of 246 stops, `Replace` with a backup in 180 of 255, a move that replaces in 0 of 249.
- **The fallback loses files too.** When `Replace` fails, as with a repo on another drive, the released code copies over the old file, which empties it first: 5 empty files in 427 stops (run 52384899165).

## What changes

`variant.patch`, on the released 0.2.140 at `137c48fd127fa5755cb3312405e6afdb0defccb5`. Only `Write-Note` in `plugin/hooks/win/si.ps1` and what it calls. All of these are written through it: topics, a repo's `CLAUDE.local.md`, the history, the log, the counters of use, and the draft of a skill.

- **The new file takes the place of the old one in one move:** `[IO.File]::Move` with overwrite in PowerShell 7, `MoveFile` of `Microsoft.VisualBasic` in 5.1, which has no other.
- **It is written in the same folder first,** as `<name>.self-improve.tmp`, so that another drive needs no copy and a new file gets the rights of its folder. Files in the plugin's own folder still go through `write.tmp.<number>` there. When a stop leaves such a file, the next save of the same notes file uses it up.
- **An open file:** Windows answers a move with "access denied" (code 5) while another program has the old file open. `Write-Note` now waits up to 2 seconds for that too. **Only when it is still open after that** it does what 0.2.140 does at once, `Replace` and then `Copy`. So no save is refused that worked before, and what stays open of the gap is this one case.
- **Rights:** a file with rights of its own keeps them; they are read and set only for such a file. If that fails, `Replace` is used, which keeps them.
- **A link** stays a link, and the file it points to is replaced. **A read-only file** is refused as before, now with those words.

**Simpler ways, compared:**
- **Only the call, nothing else** (2 lines). It would lose a file's own rights, turn a link into a file, and refuse a save at once when the file is open for a moment.
- **No last resort.** This was the first form, tried in run 52384899165: a save into a file that another program keeps open, and that 0.2.140 can still replace or overwrite, was refused. Dropped, since that took something away that works today.
- **Let the next command bring the file back.** More code, and the file would be missing for every session that starts in between.
- **Say it in the limits only.** Costs nothing, but a whole file with the user's own words can go without a word.

**A `~RF….TMP` file from an earlier loss** is left alone and not named by the plugin. It stays as it is, and `docs/limits.md` says what to do with it. Naming it can be an item of its own.

**With 373** (rows 133 and 134, passed, for the same version): that change touches only bash files. Its `variant.patch`, then the two of this plan, apply to the base one after the other without a conflict.

**The checks** (`checks.patch`, `dev/test_windows.py`, in both PowerShells without Git Bash): while a notes file is written for 6 seconds it is out of sight in less than 1 look of 20, and it is whole when that is ended; a file with rights of its own keeps them.

## The trials

Not part of the count, on GitHub's Windows machines with PowerShell 5.1 and 7, and with 7 on Linux.

- **Run 52384899165,** the first form without a last resort: no file lost in 1,151 stops with the change, 32 files lost in 1,137 without it. A save into a file that another program keeps open was refused, so the form was changed.
- **Run 52386991266,** the form of this plan, seed 37602: no file lost in 1,017 stops with the change, 22 in 1,544 without it. Every case with an open, read-only or linked file, with own rights and on another drive came out as before or better. 112 random steps in each of the three jobs gave the same replies and bytes. A save took 1.03 to 1.07 times as long on Windows and 1.01 on Linux. The new script checks: 604 of 604 with the change in each PowerShell. Without it, the one that looks at the file all the time fails in both (missing in 184,905 of 609,620 looks in 7, 231,736 of 906,283 in 5.1), and the one on rights passes, since that is no fault of 0.2.140.
- **What that run corrected in the probe:** stops of `Write-Note` alone lost only 1 and 9 files where 10 were asked for. Whether a stop hits the moment is chance, but that the file is missing for a moment is seen every time. So condition 3 now asks for both, and condition 2 also limits such moments.
- **Run 52390299328,** every script check with the change, all systems: all passed, both PowerShells, Copilot and the real Claude Code with a stand-in for the model's server included.
- **Run 52390299192,** seed 37603: no file lost in 1,152 stops with the change, 34 in 1,714 without it. All conditions held but one: with PowerShell 7 the file was seen missing in 2 of 285 stops with the change, where none was allowed. It was whole after both.
- **Why** (`look.py`, run 52394670321, three files written and looked at all the time, 8 minutes in four jobs): the last resort never ran. Windows itself hides a file for a blink while another is moved over it: 0 to 0.34% of the looks at a bare move in PowerShell, 0.002 to 0.15% with Python's `os.replace`, 0.002 to 0.24% with `Write-Note`. With `Replace` it is 25 to 30%. That a stop falls into that blink and loses the file was never seen. So condition 2 and the script check now allow a blink, and still fail without the change.
- **Run 52396172153,** the probe and the checks of this plan, seed 37604: all conditions held in all three jobs. No file lost in 834 stops with the change, 35 in 1,285 without it; a save took 1.03 and 1.06 times as long on Windows, 1.01 on Linux. The new script checks: 604 of 604 with the change in each PowerShell, 603 without it, where the look at the file fails.

## The count

`run.yml` in this folder, once, on `koen/project-thread-9hm9ru`. b is the base, v is b with `variant.patch`; the run first checks that v is what lies on the branch. `probe.py` runs with seeds 37611 and 37612, with PowerShell 5.1 and 7 on Windows and 7 on Linux. The script checks run beside it on the same commit, every job of `checks.yml`, copied to `checks-376.yml` for that push.

## What follows, fixed beforehand

It passes when all of these hold in every job. `probe.py` judges 1 to 6; 1, 2, 3 and 5 on Windows only.

1. v: a save, a correction or an undo is ended at a random moment, most of them while they write, on a topic and on a repo's `CLAUDE.local.md`, 100 times or more. Every file that was there before is still there and not empty. The notes are as before or as after the command, an undo of many lines also in between (row 118). History and log are not shorter. The next save into the same file is saved, keeps every older note and the user's own words, and leaves no temporary file beside it.
2. v: `Write-Note` as it stands in `si.ps1` writes a topic, a repo's file, the history and a file on another drive all the time, and is ended 50 times or more. Each file is whole afterwards, and one was seen missing in at most 1 of 20 stops.
3. b: the same finds the fault: 3 or more files lost by stops in 1 and 2 together, and a file seen missing 50 times or more. If only this fails, the run counts for nothing, and a new seed needs a change of this plan on `main` first.
4. In 12 random series of saves, corrections, removals and undos every reply and every byte in the home and the repo is the same in b and v; 30 steps or more changed something.
5. A file that another program holds open, for a moment or all the time, with each way of sharing it; one that is read-only; one with rights as its folder gives them, with one more, and for this user alone; one behind a link and in a linked folder; one beside a `~RF….TMP` file of an earlier stop; one on another drive. v saves whenever b does, the file is right afterwards, nothing temporary is left, the rights are the same as before the save, a link is still a link, and the `.TMP` file is untouched.
6. A save takes at most 1.15 times as long, as the median of 24 pairs that start with b and v by turns.
7. Every job of the script checks passes, except `docs`, which may fail by the number of checks in the changelog only. Two known failures are excused once each, and the job then has to pass when it is run again whole: a crash of Git Bash itself (row 104), only when a failed check of `test_sync.py` prints `no answer, exit code 2147483652`; and the folder of a stopped trial in Git Bash (row 137), only when "a copy that takes too long is given up: the skill is kept, says so, and nothing is left" is the one check that failed.

If one fails, 376 is not released and row 138 stays a named limit. It is judged once. A job that GitHub ends for a reason of its own is run again with the same seed.

When it passes, `limits.patch` changes the entry in `docs/limits.md`. When the version it goes into has other changes in the PowerShell part, the probe and every script check run once more on the joined commit, with new seeds written down before and the same limits.

## Not tested, and what stays open

- **A file that another program keeps open for more than 2 seconds** is still written the old way, and a stop in just that moment can still lose it.
- **A blink:** another program that looks at the file just while it is replaced can still find none, far more rarely than before. The next look finds it.
- **A hidden notes file** is no longer hidden after a save. Other special properties of a file, such as encryption or a second name (hard link), were not looked at.
- **A folder in which the user may change files but not make new ones:** by reading, the save is refused, where 0.2.140 could copy over the file.
- **After a stop** a file `<name>.self-improve.tmp` can stay beside the notes until the next save of that notes file. In a repo git shows it as a new file, as it does the `~RF….TMP` file of today.
- **A stop between the notes file and the history:** the note is there, but `undo` doesn't know it. As before.
- **Files that are written without `Write-Note`:** the settings on the first session, and lines that are added at the end of a file. By reading, neither takes an old text away.
- **A computer that loses power.** The probe only ends programs.
- **With Git Bash** the bash part is used, and nothing changes there.
- A user's own Windows computer, OneDrive, a network drive, and VS Code's Copilot.

## Result

**Passed.** Counted once on 2026-12-28 at `25ded52d8c2c228544619fe0ad82331cf43d9ea6`, runs 52400554135 (`probe.py`, 6 jobs) and 52400554170 (script checks, 68 jobs). All 74 jobs passed at the first try, `docs` too. Nothing was run again and no limit was changed. In the plugin since 0.2.141. On the joined commit `17683649`, with 373 and rows 130 and 131 in it, the probe ran once more with seeds 37621 and 37622, written down before: all conditions held in all six jobs (run 52405722261), with no file lost in 1,870 stops, 68 in 2,766 without the change, and a save at most 1.08 times as long. Of the script checks 67 of 68 jobs passed (run 52405720383); `docs` failed by the number of checks in the changelog only.

**Changed after the count.** A review before the release found that a repo could bring a link under the fixed name of the new file, `CLAUDE.local.md.self-improve.tmp`, and so lead the notes elsewhere. Since then what lies under that name is taken away first, without touching what it leads to, the file is opened only as a new one and gets its rights before the text, and git ignores it. So what is released is not the counted patch to the letter. The probe ran once more on that version, with seeds 37631 and 37632, written down before, against the old way of writing: all conditions held in all six jobs (run 52424989948), no file lost in 1,903 stops, 78 in 2,897 with the old way, a save at most 1.10 times as long.

| Windows, seeds 37611 and 37612 | b: files lost by stops | v: files lost by stops | v: file seen missing (limit 1 in 20 stops) | time of a save in v (limit 1.15) |
|---|---|---|---|---|
| PowerShell 5.1, commands | 14 in 421 | 0 in 439 | | 1.07, 1.07 |
| PowerShell 5.1, `Write-Note` alone | 14 in 998 | 0 in 497 | 0 | |
| PowerShell 7, commands | 21 in 396 | 0 in 409 | | 1.04, 1.03 |
| PowerShell 7, `Write-Note` alone | 7 in 784 | 0 in 476 | 0 | |

- **Together:** no file lost or torn in 1,821 stops with the change, 56 files lost in 2,599 without it. Without it the file was also seen missing in 1,407 of the 1,782 stops of `Write-Note` alone.
- **After every stopped command** of v the next save kept all older notes and the user's own words, and left nothing temporary beside them.
- **Random series:** 0 differences in 1,008 steps, 851 of which changed something. With PowerShell 7 on Linux a save took 1.02 and 1.01 times as long.
- **Files held open, read-only, linked, with own rights, on another drive:** no save refused that 0.2.140 does.
- What stays open is listed above. Two sentences for `docs/limits.md`, which `limits.patch` lacks, are in `limits-more.md`.
