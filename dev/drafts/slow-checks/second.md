# Experiment 322: the second attempt at 308

Declared as a second attempt: the first one (`plan.md`, run 51839851845) failed at condition 4 on the Mac, by a fault of its test. All of it is run again, on new machines,
and only this run is judged. Nothing of the first is counted with it.

- **The plugin's change:** `variant.patch`, the same byte for byte, against ac72c5bb.
  The plugin of 0.2.137 (branch `ci/0.2.137-3`, not released yet when this was written) differs from ac72c5bb by the version number alone, in 17 files, and the patch applies to it.
- **The test's change:** "a trial that is ended by the system" is ended with `sh -c 'kill -9 $PPID'`. `kill -9 $BASHPID` did nothing in the Mac's bash 3.2, which has no
  `BASHPID`. Each of the three forced ends is now also asked for by its code (137, 0 and 1), which shows that it really happened. The other checks are the same.
- **Before the run:** the changed test is tried once on Windows and macOS, a look that is not counted: with the change all checks pass, and with the plugin of ac72c5bb,
  which does not have it, exactly the three forced ends fail.
  Done on 2026-12-25 (run 51842274233): with the change 167 of 167 on Windows and 176 of 176 on macOS; without it exactly these three fail on both (164 of 167, 173 of 176).
- **Counting, the run and the limits:** those of `plan.md`, conditions 1 to 4, unchanged. The comparison of condition 2 is made anew within the run,
  with new seeds (4 to 6, 4,000 texts each). The workflow is `run.yml`, on the branch `ci/slow-checks-322`. A job that ends by a fault of
  the machine, before it has measured anything, is run again; nothing else is.
- **What follows:** released when all four conditions hold; otherwise rows 74 and 75 stay open and the change stays out.

## Result (2026-12-25, run 51845505495, commit 5021ca8b on `ci/slow-checks-322`)

**It did not pass: condition 4 does not hold on Windows. Nothing of it is released.** Ten of eleven jobs passed; none was run again.

| | Windows | macOS | Linux |
|---|---|---|---|
| "full of escaped quotes", median: 0.2.136, ac72c5bb, this change | 2.884, 2.416, 1.685 s | 3.003, 2.979, 1.416 s | 0.733, 0.633, 0.335 s |
| "key at the end", the same | 2.885, 2.406, 1.682 s | 2.870, 2.924, 1.341 s | 0.735, 0.629, 0.337 s |
| a small call, the same | 35, 34, 34 ms | 7, 7, 7 ms | 4, 4, 4 ms |
| checks of the guard | 418 of 418 | 418 of 418 | 418 of 418 |
| made-up texts with another answer | not compared | 0 of 12,000 | 0 of 12,000 |
| checks of a trial | **166 of 167** | 176 of 176 | 173 of 173 |

1. Holds: 0.58 of the time of 0.2.136 on Windows for both checks, 0.47 on macOS.
2. Holds. A guard with a fault put in was found out in 988 of the 12,000 texts, so the comparison can fail.
3. Holds: no call was longer at the median.
4. **Does not hold.** The three trials ended by force said so and kept nothing, on every system. But another check failed on Windows: "a copy that takes too long is given up: the skill is
   kept, says so, and nothing is left". The reply was right; the throwaway folder `si-try.…` was still there. The same check passed on the same commit in the script checks that ran beside it
   (run 51845505374), and in run 51842274233.

**Why, looked at afterwards** (`look_left.py`, run 51847304605, four Windows machines, by turns; not counted): the fault is older than this change. The plugin of ac72c5bb, which is that of 0.2.137,
left the folder in 9 of 132 copies that were given up, and the one with this change in 2 of 130. A second later the folder could be removed in all but one of the 11 (there Python was refused a
read-only file of git, which says nothing about the plugin). The likely cause: a program that starts while the job is being stopped is not in the list of what to stop, and still has a file open when the
folder is taken away, which was tried once. The folder holds a part of the project; the next trial that makes a copy removes it once it is a day old.

It stays a failed run: the limit said that no check of a trial may fail, and the run is judged once.

The repair, tried in the same way (run 51849079576; a look, not counted): the plugin of 0.2.137 left the folder in 24 of 216 tries, 18 of them on one machine, and the one that asks again in none of 215.
