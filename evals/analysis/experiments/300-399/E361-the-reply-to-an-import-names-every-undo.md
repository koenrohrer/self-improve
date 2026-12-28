# Experiment 361: the reply to an import names every undo it takes (row 97)

"Import my Cursor rules" can save lines from several files at once. Each file is a change of its own in the history, so one undo takes back the last file only, and nothing says that there is more.

## What changes

`variant.patch` and `checks.patch`, on the released 0.2.139 at `4e614fbd7d873ed7a32e76cfb76b615ba7daf72c`. After an import that saved lines from two files or more, the reply has one more sentence: "Say so in half a sentence: this import is 3 changes, one for each file. When the user wants it undone, run all of these, one after the other: undo 7, undo 6, undo 5. A single undo takes back one file only." The skill for the import says the same. Three lines of shell; undo and the history stay as they are. PowerShell has no import.

## Compared with one undo for the whole import

That was built and tried first, with all lines of an import under one number (commit 2a6f966ccc10097c27f2f8473e6930c4a9c0b011 on `koen/project-thread-9hm9ru`). It is left out:

- **Cut short halfway, it can't be finished.** Undo writes the notes after each line and the history only at the end. The release thread stopped an undo of 200 lines from 5 files after about 20: with one number all 179 other lines were stuck, with a number for each file only 20. To repair that, undo has to be rewritten (row 118), for an import that is rarely that large.
- **It is all or nothing.** When one imported line was corrected since, nothing goes until the correction is taken back. With a number for each file the other files' lines go all the same.
- **It took more each time it was looked at:** a lock that is kept fresh, and a text on what to do when undo refuses.

With the sentence the user still says "undo that" once; Claude runs the undos.

## Seen before the plan

- **The first form,** on Windows (Git Bash), macOS and Linux, run 51976246397: b left lines behind in every import from several files.
- **This form,** on Linux only: `probe.py` with seed 63 held all conditions, on the join before the release (`c6e526a1`). With seeds 71 to 73 and as few series as on Windows an earlier form failed condition 7 alone; it now draws more races and more homes in auto mode, and held with seeds 71 to 76. `test_import.py` passed 237 of 237, `test_si.py` 1598 of 1598. Without the change one of the two new checks fails; the other asks that nothing is said for one file.

- **This form on GitHub's machines,** run 51985290899, seeds 36093 and 36094, on the join `a16e4c12`, whose plugin the release was planned with: all conditions held in all six jobs, on Windows (Git Bash), macOS and Linux, with 23 to 110 imports each. On Windows one job drew only just enough imports into the repo's own notes, so the probe now runs 6 series there in place of 4.

## The count

`run.yml` in this folder, once, on `koen/project-thread-9hm9ru`. b is the base, v is b with `variant.patch`; the run first checks that v is what lies on the branch. `probe.py` runs with seeds 36101 and 36102 on Windows (Git Bash), macOS and Linux. The script checks run beside it on the same commit, every job of `checks.yml`, copied to `checks-361.yml` for that push.

## What follows, fixed beforehand

It passes when all of these hold on every system and with every seed. `probe.py` judges 1 to 7.

1. v: after an import that saved from several files the reply has the sentence, with the right number, and the undos it names give the notes files as they were, byte for byte. After an import from one file there is no such sentence, and one undo is enough.
2. b: one undo leaves some of every import from several files, and of no other.
3. Everything else is the same in b and v: every byte in the home and the repo, the history included, and every reply without the sentence.
4. One line corrected since: the named undos take back every other file's lines.
5. Another session saves between two files of an import, as a real race: the named undos take back the whole import and nothing of the other session.
6. A history that cannot be written: the same notes, and the same reply but for the sentence. Not on Windows, where making the link needs special rights.
7. Enough was seen: at least 8 imports from several files, 5 with a line corrected since, 3 with another session in between, 3 into a new file and 3 into the repo's own notes. If only this fails, the run counts for nothing, and a new seed needs a new plan.
8. Every job of the script checks passes, except `docs`, which may fail by the number of checks in the changelog only. A crash of Git Bash itself (row 104) is excused once: only when a failed check of `test_sync.py` prints `no answer, exit code 2147483652`. That job is run again whole, once, and then has to pass.

If one fails, 361 is not released and row 97 stays a named limit. It is judged once. A job that GitHub ends for a reason of its own is run again with the same seed.

**Then once more on the joined commit.** The parts change the same places: that of 360 in `history.sh` does not go in on top of 364 by itself. So the joined code is not what was counted. Before a release the probes of 360, 361 and 364, as far as each passed its count, and every script check run once more on the joined commit, with new seeds that are written down before, the same limits, and as b the joined commit without the part looked at. A part that fails there stays out, and what is left is joined and run again.

When it passes, `limits.patch` goes with it.

## Not tested, and what stays open

- Whether Claude passes the sentence on and runs every undo: no model takes part.
- In a later session the sentence is gone. "Show the history of my notes" lists the changes, each with its number.
- When the history cannot be written, the sentence names undos that will not work.
- An undo cut short halfway (row 118) can still leave one file's lines stuck.
- A user's own Windows computer.

## Result

**Passed, all eight conditions,** counted once on 2026-12-28 at `77a53170`, runs 52333733690 (`probe.py`) and 52333733707 (script checks). Nothing was run again.

| Seeds 36101 and 36102, each on its own machine | imports | from several files, one undo leaves some (b) | the undos named by v take back all | with a line corrected since | with another session in between |
|---|---|---|---|---|---|
| Linux | 111, 111 | 80, 79 | 80, 79 | 61, 68 | 13, 18 |
| macOS | 111, 111 | 80, 79 | 80, 79 | 61, 68 | 20, 22 |
| Windows (Git Bash) | 50, 44 | 37, 34 | 37, 34 | 29, 34 | 12, 12 |

- The commands are the same for one seed on Linux and macOS, so the 389 imports from several files are not 389 different cases. Windows runs fewer series.
- After an import from one file the sentence never came, and one undo was enough. All other bytes and replies were the same in b and v.
- A history that cannot be written was tried with 4 imports per job on Linux and macOS, and not on Windows, as the plan says.
- The script checks: all 66 jobs passed, `docs` among them, and the crash of Git Bash did not come.

In the plugin since 0.2.140. The run on the joined commit passed too, all conditions in all six jobs ([run 52349848319](https://github.com/koenrohrer/self-improve/actions/runs/52349848319)). Not shown: what the section above names.
