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
