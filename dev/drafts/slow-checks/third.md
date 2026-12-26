# Experiment 326: the third and last attempt at a faster check for secrets

This is the third attempt at what 308 (`plan.md`) and 322 (`second.md`) tried. Both failed at condition 4: 308 by a fault of its test on the Mac, 322 because a trial of a new skill that was given up on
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
