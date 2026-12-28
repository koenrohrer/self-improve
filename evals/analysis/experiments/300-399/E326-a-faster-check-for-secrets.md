# Experiment 326: The check for secrets is faster on long text full of quotes, third and last attempt

**Released in 0.2.139.** The plan was on `main` before the count, first written in `9a1bca96`, then in `dev/drafts/slow-checks/third.md`. Its scripts and the patch are still in `dev/drafts/slow-checks/`, beside the two attempts before it.

This is the third attempt at what 308 (`dev/drafts/slow-checks/plan.md`) and 322 (`dev/drafts/slow-checks/second.md`) tried. Both failed at condition 4: 308 by a fault of its test on the Mac, 322 because a trial of a new skill that was given up on
Windows left its throwaway folder. Those results stand. All of it is run again, and only this run is judged. **If this one fails too, the speed-up is dropped.**

- **The change:** `third.patch`, against 10c27c38, the join of 0.2.138 (its plugin is that of af2d719b). It changes one file, `plugin/hooks/secret-guard.sh`: long text full of backslashes is put together in
  one pass and in pieces, in place of two passes. What the guard refuses is meant to stay the same.
- **Counting:** as in `second.md`: the times of the two large checks and a small call against 0.2.136 and the join, by turns; every check of the guard; every check of a trial; the comparison of 12,000
  made-up texts, now of the join against the change, with seeds 7 to 9. The run is `third.yml`, on the branch `ci/slow-checks-326`: 10c27c38 with the patch and nothing else under `plugin/`.
  A job that ends by a fault of the machine, before it has measured anything, is run again; nothing else is.

## What was dropped, before anything was counted

308 and 322 also changed how a new skill is tried. Since 0.2.138 (experiment 323) no step of a skill is run where there is no sandbox, and so never on Windows. With that:

- **The folder that stays behind (row 85)** was seen on Windows only, after a copy of the project that took too long. No copy is made there any more. The repair is dropped; it stands in 71224e55
  (`try_clean` asks again for up to two seconds), should Windows get trials again.
- **Naming a trial that was cut off (row 75)** was made for one trial that ended without a word, on Windows; 1,073 repeats all answered. The kind of trial that was seen to do it is not run any more. It is
  dropped too, with its three checks and its line in the skill `skill-upkeep`. That a trial on a Mac or Linux could be cut off without a word has not been seen, and is not ruled out.

## Seen before the plan (a look, not counted)

The times on the join (run 51890724251), 0.2.136, the join and the change: 3.57, 2.94 and 1.97 seconds on Windows, 3.50, 3.30 and 1.57 on macOS, 0.87, 0.76 and 0.43 on Linux for "full of escaped quotes";
"key at the end" the same within 0.3 seconds. A small call took 44, 10 and 4 to 5 ms with each of the three.

## What follows, fixed beforehand

It is released when all of these hold, and otherwise stays out. They are the limits of 308 and 322; only what belongs to the dropped parts is gone.

1. the median of each large check is at most 0.75 of that of 0.2.136 on Windows and on macOS;
2. no made-up text gets another answer in the comparison, and no check of the guard fails;
3. a small call takes no more than 5 ms longer at the median than with either of the others, on every system;
4. no check of a trial fails.

The other script checks run beside it on the same commit. They are told and not judged here: no version goes out before all of them pass.

## What it cannot show

- The comparison of the texts is not made in Git Bash.
- PowerShell without Git Bash has a guard of its own, which this does not touch.
- How much faster ordinary short text is checked: it is not meant to change.

## Result (2026-12-26, run 51894818756, commit 9743031e on `ci/slow-checks-326`)

**It passed: all four limits hold.** None of the eleven jobs was run again.

| | Windows | macOS | Linux |
|---|---|---|---|
| "full of escaped quotes", median: 0.2.136, the join, this change | 2.239, 1.894, 1.215 s | 3.087, 2.828, 1.412 s | 1.065, 0.927, 0.535 s |
| "key at the end", the same | 2.229, 1.854, 1.198 s | 2.891, 2.687, 1.236 s | 1.057, 0.925, 0.529 s |
| a small call, the same | 30, 30, 30 ms | 7, 7, 8 ms | 6, 5, 5 ms |
| checks of the guard | 492 of 492 | 492 of 492 | 492 of 492 |
| made-up texts with another answer | not compared | 0 of 12,000 | 0 of 12,000 |
| checks of a trial | 205 of 205 | 215 of 215 | 212 of 212 |

1. Holds: 0.54 of the time of 0.2.136 on Windows for both checks, 0.46 and 0.43 on macOS.
2. Holds. A guard with a fault put in was found out in 972 of the 12,000 texts, so the comparison can fail.
3. Holds: at most 1 ms longer at the median, on macOS.
4. Holds.

**The script checks beside it, told and not judged** (run 51894818683): 59 of 61 jobs passed. One failure is the number of checks in the changelog, which the version sets. The other is on Windows, in `test_try.py`:
"the same command in another form: a message of words" was refused, because `git add -A && git commit` said "nothing to commit" in the copy. The same file passed 205 of 205 on the same commit in the run that is judged. The guard has
no part in what git finds changed. A guess, not looked into: the test changes a file to another text of the same length right after a commit, and git goes by size and time, so that it misses the change when all of it falls into
one second. It has to pass, or be explained, before a version goes out.

**Before a version goes out with it:** `compare_guard.py` also runs in Git Bash on Windows, on the join, with new seeds. In a bash of version 5 the patch changes one place, how the pieces between quotes are read, and Git Bash's bash is
that of Cygwin, which has sorted single bytes in its own way before (the byte a0 in `plain_signs`). The 492 checks passed there, but no made-up text was compared. This is a check of the join and does not judge 326 anew; one text with
another answer stops the release. The script needs the path of Git Bash and of its programs first.
