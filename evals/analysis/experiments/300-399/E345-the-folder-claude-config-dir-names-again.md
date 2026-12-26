# Experiment 345: The plugin works in the folder that CLAUDE_CONFIG_DIR names, second attempt

**Released in 0.2.139.** The plan was on `main` before the count, first written in `0f88350c`, then in `dev/drafts/config-dir/plan-345.md`. Its scripts and patches now lie in `E345-set/`, as they were; where they name a path, it is the old one.

329 did not pass (`E329-the-folder-claude-config-dir-names.md`): the repair did what it should on every system, but two script checks failed. That result stands. This is a new count of everything, with the same four conditions and the same limits.

**This is the last attempt.** By the owner's rule an idea is dropped after two failed tries. If 345 does not pass, the repair is dropped, the known limit stays in `docs/limits.md`, and only the owner can take it up again.

## What is different from 329

- The plugin's change is the same, moved onto the join for the version after 0.2.138 (dfe7483f), because that is what would be released. Six commits, only to go out together: ee0b8bbd (saving, loading, old notes),
  2d6f811f (guard, ask mode, hook filters), 4676105e (the trial of a skill), 58e3674e, 4cec9dd5 and 00863014 (tests, and one line of `docs/limits.md`; nothing under `plugin/`). Two files clashed in four lines each: the join's new line for the
  log (row 107) stays, with the folder's name from this change. If later parts of that version touch the same files, whoever joins them settles it, and every script check runs again on the joined commit.
- `test_hook_text.py` knows the ten hook texts that are for the folder the variable names. With the variable set to a made-up folder, each has to stop a made-up key written there; with it unset, each has to end without a word.
  The other texts are held to what they were held to before. This test failed in 329 because it did not know them.
- `test_sync.py` asks more about a sync that says nothing: see the next part.

## The sync without an answer, and how a crash is judged

In 329 one sync on Windows gave no answer after another had been killed; why, that run did not keep. Such an end is now caught and named: exit code 2147483652 (0x80000004), nothing printed. Windows ends `bash.exe` itself. It happened without this
change too: under load in 2 of 40 runs of that section without it and in 1 of 40 with it (run 51899200994), and experiment 261 had met the same code. Without that load it was not seen in 24 runs (51893695504). A report with this
code and Git Bash's handling of signals in its title is open to read at git-for-windows/git, issue 6595; its text could not be fetched. That the one in 329 was the same is likely, not shown.

The rule, fixed before the count, the same with the change and without it, and built into `test_sync.py`:

- It counts as a crash of Git Bash only if a sync ends with exactly this code and prints nothing at all.
- It is forgiven at one place only: in the series of the section "faults" that kills a sync at each of its moves and lets both computers sync again. There no note may be torn after it, the lock it left is made old, that computer
  syncs once more, and then both computers have to hold what they hold without a crash.
- **At most one crash in that series.** Two, or one with a note torn or missing after it, and 345 does not pass. The number is told in the result.
- Everywhere else a crash is a failed check that shows the code: in every other section, and in the rest of "faults", its git part too. A `sync now` that says nothing for any other reason is a failed check everywhere,
  unless the test killed it itself; before, it passed when the notes came out right.
- In every other test file a failed check is a failure, whatever ended the program.

Tried with planted crashes on Linux (`plant.py`): a sync is really killed at its first move, so that its lock stays, and then answers as a crashed one does. In the series one crash passes and is told, also when it hits the sync that is to be
killed; two fail; one with a note cut in half fails; one whose repeat crashes too fails; one that ends with another code fails. One crash outside the series fails, tried in the first and in the git part of "faults" and in all nine other sections.
The first version of this check (4cec9dd5) forgave a crash in every section and counted it in one; a second reader found that before anything was counted.

What a crash leaves behind was watched and not only read in the code (run 51904369093, five Windows machines, the lock really waited out): in 128 runs of the section Git Bash crashed three times, twice without the change and once with it. Each
time the notes were whole, the next sync went through once the lock was over five minutes old, and both computers held what they should. Both looks under load together: 4 crashes in 104 runs without the change, 2 in 104 with it.

## Seen before the plan (looks, not counted)

- On Linux: `test_config_dir.py` 100 of 100, `test_si.py` 1,552 of 1,552, `test_try.py` 212 of 212, `test_secret_guard.py` 492 of 492, `test_hook_text.py` 76 of 76, `app.py` ok everywhere, `loads.py` 4 of 4 inside and outside the
  home folder, `cost.py` 0.0 ms more than an empty shell with the variable unset.
- Every script check on GitHub's machines (run 51899104325, on 58e3674e's files): 65 of 66 jobs passed, among them all parts of `test_sync.py` and `test_hook_text.py` on Linux, macOS and Windows. The one that failed is the number of
  checks in the changelog, which is written at the release (it says 1,552, 1,554 ran). The same on the released 0.2.138 (run 51897320997). `test_sync.py` was changed after that: on 00863014 all seven parts passed on macOS and Windows (run 51914655089), without a crash, and 155 of 155 on Linux.

## The count

`run-345.yml`, on GitHub's machines, once, and `checks.yml` started by hand on the same commit, once. A job that ends by a fault of the machine, before it has measured anything, is run again; nothing else is.
What runs and where is as in 329. BASE is dfe7483f, the join without the change.

## What follows, fixed beforehand

It goes into the next version when all of these hold, and otherwise is dropped:

1. every check of `test_config_dir.py` passes on all five (Linux, macOS, Windows with Git Bash, PowerShell 5.1 and 7), and without the change at least one fails for each of: the save, the guard, the no in ask mode. If none
   fails there, the run did not put the repair to the test, and the limit does not hold;
2. `app.py` says ok in 24 of 24 on Linux and macOS, and `loads.py` says 4 of 4 on both, for a repo inside and outside the home folder;
3. `cost.py`: with the variable unset the hook takes at most 2 ms longer than an empty shell at the median, on both systems;
4. every script check passes. Only the number of checks in the changelog may be off: it is written at the release. A crash of Git Bash is judged by the rule above.

## What it cannot show

- **Not tested at all: a real Claude Code on Windows with the variable set**, so whether the new filters in `hooks.json` match a Windows path there is not known.
- That Git Bash no longer crashes: it does, with the change and without it.
- Any real user's two setups side by side, and whether a real model asks about the old notes in the words it is given.

## Result: passed (2026-12-26, commit 2930496f, runs 51918407075 and 51918405560, each once)

All four conditions hold. No job was run again.

1. `test_config_dir.py`: 100 of 100 on Linux and on macOS, 86 of 86 on Windows with Git Bash, 76 of 76 in PowerShell 5.1 and in 7. Without the change 71 of 100 fail, 8 of them for the save, 9 for the guard, 8 for the no in ask mode.
2. `app.py` ok in 24 of 24 and `loads.py` 4 of 4, inside and outside the home folder, on Linux and on macOS, with Claude Code 2.1.358.
3. With the variable unset the hook took as long as an empty shell: 0.8 ms on Linux, 4.1 on macOS. Told only: 30.9 on Windows with Git Bash, the same as an empty shell there. With the variable set 7.2, 14.3 and 75.7 ms.
4. 65 of 66 jobs of the script checks passed. The one that failed is the number of checks in the changelog alone (it says 1,552, 1,554 ran), which is written at the release. Git Bash did not crash in the series of killed syncs, so the rule for
   that was not needed.

What ran is `plugin/` and `test_sync.py` of 00863014. Beside it, `test_docs.py` and `test_try.py` had two repairs from main (row 105, and the check for the marks of a merge). Still not tested: a real Claude Code on Windows with the variable set.

**Judged a second time** on 2026-12-26 by the session that joins, from the logs of both runs: the same result, passed.

- The counted commit has `plugin/`, `test_sync.py`, `test_config_dir.py` and `test_hook_text.py` of 00863014, and the job and the scripts of the plan. Beside them, `test_docs.py` is main's and `test_try.py` differs from 00863014's by main's repair for row 105 alone.
- Every number above was found again in the logs. In both runs each job ran once, and only `docs` was not green: 29 of 30, the count in the changelog. No crash of Git Bash was printed anywhere.
- Against main's test files, no check is missing in the counted tree: the 13 lines of main that are not in it were altered, and ask the same or more.
