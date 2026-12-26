# Experiment 345: the second attempt at 329, the folder CLAUDE_CONFIG_DIR names (row 87)

329 did not pass (`plan.md`): the repair did what it should on every system, but two script checks failed. That result stands. This is a new count of everything, with the same four conditions and the same limits.

## What is different from 329

- The plugin's change is the same, moved without a clash onto the released 0.2.138. Four commits on 218f595b, only to go out together: 87d17a50 (saving, loading, old notes), 42c4df58 (guard, ask mode, hook filters),
  cc217586 (the trial of a skill), 5badd59c (tests and one line of `docs/limits.md`; nothing under `plugin/`).
- `test_hook_text.py` knows the ten hook texts that are for the folder the variable names. With the variable set to a made-up folder, each has to stop a made-up key written there; with it unset, each has to end without a word.
  The other texts are held to what they were held to before. This test failed in 329 because it did not know them.
- `test_sync.py` shows the exit code of a sync that gives no answer (row 104). What it asks for has not changed.

## The sync without an answer: cause unknown

In 329 one sync on Windows gave no answer after another had been killed. It has not come back: that section passed 12 times with the change and 12 times without it on two Windows machines, by turns (run 51893695504), five times each on Linux, and once more in the run below. So it is not known whether the change has a part in it. It is not repaired, and **condition 4 is not made softer for it**: if it comes back in the count, 345 does not pass, and the exit code is then there to look at.

## Seen before the plan (looks, not counted)

- On Linux, on 5badd59c: `test_config_dir.py` 100 of 100, `test_si.py` 1,552 of 1,552, `test_try.py` 210 of 210, `test_hook_text.py` 76 of 76 and the other files of `check.py`.
- Every script check on GitHub's machines (run 51897320997, on 973a4cbc, which holds the same files as 5badd59c): 65 of 66 jobs passed, among them `test_hook_text.py` on Linux, macOS and Windows and
  all parts of `test_sync.py`. The one that failed is the number of checks in the changelog, which is written at the release (it says 1,552, 1,554 ran).
- `app.py`, `loads.py` and `cost.py` were last run in 329, on the same change on the older base.

## The count

`run-345.yml`, on GitHub's machines, once, and `checks.yml` started by hand on the same commit, once. A job that ends by a fault of the machine, before it has measured anything, is run again; nothing else is.
What runs and where is as in 329. BASE is 218f595b, the released 0.2.138 without the change.

## What follows, fixed beforehand

It is released when all of these hold, and otherwise stays out:

1. every check of `test_config_dir.py` passes on all five (Linux, macOS, Windows with Git Bash, PowerShell 5.1 and 7), and without the change at least one fails for each of: the save, the guard, the no in ask mode. If none
   fails there, the run did not put the repair to the test, and the limit does not hold;
2. `app.py` says ok in 24 of 24 on Linux and macOS, and `loads.py` says 4 of 4 on both, for a repo inside and outside the home folder;
3. `cost.py`: with the variable unset the hook takes at most 2 ms longer than an empty shell at the median, on both systems;
4. every script check passes. Only the number of checks in the changelog may be off: it is written at the release.

## What it cannot show

- **Not tested at all: a real Claude Code on Windows with the variable set**, so whether the new filters in `hooks.json` match a Windows path there is not known.
- That a fault as rare as the sync without an answer is gone.
- Any real user's two setups side by side, and whether a real model asks about the old notes in the words it is given.
