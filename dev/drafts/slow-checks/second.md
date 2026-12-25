# Second attempt at experiment 308 (its number is still to be given)

Declared as a second attempt: the first one (`plan.md`, run 51839851845) failed at condition 4 on the Mac, by a fault of its test. All of it is run again, on new machines,
and only this run is judged. Nothing of the first is counted with it.

- **The plugin's change:** `variant.patch`, the same byte for byte, against ac72c5bb.
- **The test's change:** "a trial that is ended by the system" is ended with `sh -c 'kill -9 $PPID'`. `kill -9 $BASHPID` did nothing in the Mac's bash 3.2, which has no
  `BASHPID`. The other checks are the same.
- **Before the run:** the changed test is tried once on Windows and macOS, a look that is not counted.
- **Counting, the run and the limits:** those of `plan.md`, conditions 1 to 4, unchanged. The workflow is `run.yml`, on the branch `ci/slow-checks-308b`. A job that ends by a fault of
  the machine, before it has measured anything, is run again; nothing else is.
- **What follows:** released when all four conditions hold; otherwise rows 74 and 75 stay open and the change stays out.
