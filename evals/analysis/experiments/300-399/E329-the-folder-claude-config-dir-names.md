# Experiment 329: The plugin works in the folder that CLAUDE_CONFIG_DIR names

**Not released: condition 4 failed. The second try is experiment 345.** The plan was on `main` before the count, first written in `41e88337`, then in `dev/drafts/config-dir/plan.md`. Its scripts and patches now lie in `E345-set/`, as they were; where they name a path, it is the old one.

It goes to `main` before the deciding run, which is judged once. The looks below are not that run. It is for the version after 0.2.138. It stands on af2d719b, the join of 0.2.138 with 323 in it. The count waits
until 323 is judged: if 323 fails, its commit is taken back and this change moves once more. The change is 4f534400 with the two commits
before it, on `koen/project-thread-qgrafo`; `dev/test_config_dir.py` is in there too. When the base changes, only BASE and CHANGE in `run.yml` and the two ids here do, before the count starts.

## What was wrong

With `CLAUDE_CONFIG_DIR` set, Claude Code loads notes and skills from that folder alone. The plugin used `~/.claude`: "Saved:" was shown and the note never came back. The secret guard did not watch the real
folder, and since 0.2.132 the note command in ask mode did not find the record of what the user said, and took Claude's word for a yes.

## The change, in three commits

1. The folder is worked out in one place (`lib/config-dir.sh`, `$CONF` in `win/si.ps1`): a slash at the end, a link, a blank, a relative path. The settings come over once. Notes in `~/.claude` stay there; the user
   is asked, and a yes copies them (`lib/old-notes.sh`).
2. The guard, the lock of ask mode, and ten more entries in `hooks.json`: Claude Code cannot fill in a variable in a hook's filter, so they match any folder named `rules`, `skills` or
   `self-improve` and a `projects/<name>/memory`, and end at once when the variable is unset. **The first commit must not be released without the second**: notes would be saved where the guard does not look.
3. The trial of a new skill keeps it in that folder (`lib/try.sh`, `win/try.ps1`).

## Seen before the plan (looks, not counted; Linux, Claude Code 2.1.358, a stand-in for the model)

- After the move onto ae5c1a09, the join with 323 (af2d719b differs from it under `plugin/` in one line of a text for the notes page only), on Linux: `test_config_dir.py` 100 of 100, `app.py` 24 of 24, `loads.py` 4 of 4, `test_si.py` 1,552 of 1,552, `test_try.py` 210 of 210 and every other test file. The plugin of ffead965, without the change, fails 8, 9 and 8 checks for the save, the guard and the no in ask mode.
- The same on GitHub's machines (run 51883581536, on af2d719b). Mac, Claude Code 2.1.358: `test_config_dir.py` 100 of 100, `test_try.py` 215 of 215, `app.py` 24 of 24, `loads.py` 4 of 4 inside and outside the home folder; `cost.py`
  6.6 ms with the variable unset, 6.8 for an empty shell, 22.3 with it set. Windows: `test_config_dir.py` 86 of 86 and in PowerShell 5.1 76 of 76, `test_try.py` 205 of 205, `test_windows.py tries` 169 of 169, and `alone` 567 of 567 in both
  PowerShells. `cost.py` found the wrong bash there and measured nothing; it names Git's now (run 51886119882): 37.2 ms unset, 37.0 for an empty shell, 92.4 set.
- After the first move, onto fa59ff3c, on Linux: `test_config_dir.py` 100 of 100, `app.py` 24 of 24, the note found by `loads.py` everywhere, `cost.py` 0.0 ms, `test_si.py` 1,552 of 1,552 and every other test file. What follows was seen before the move.
- `dev/test_config_dir.py`: 99 of 99 with the change, 29 of 99 with the join ffead965.
- `loads.py`: the saved note reaches the model in the main session and in a subagent, with the variable and without. Without the change it does not when the variable is set.
- `app.py`: 24 of 24. With the variable a made-up key was stopped in four of four kinds of folder, and with it or without it an edit of any other file starts no hook.
- `cost.py`: with the variable unset an edit in a folder named `rules` starts one more shell, 1.3 ms, as long as an empty one; with it set 8.3 ms. In this repo 19 of 2,135 files lie in such folders, among the
  93,303 files of the programs on the test computer 499 (307 of them rules of ESLint).
- On a Mac (run 51862642660): `test_config_dir.py` 99 of 99, `test_try.py` 207 of 207, `test_secret_guard.py` 492 of 492.
- On Windows (runs 51862642660, 51866602332 and 51868086215): with Git Bash `test_config_dir.py` 85 of 85 after one check for something that is not there on Windows was left out, `test_try.py` 198 of 198,
  `test_secret_guard.py` 492 of 492. `test_windows.py both` 1,641 of 1,641, `tries` 163 of 163, `locks` 11 of 11 after its frame got the new variable. `test_config_dir.py` 76 of 76 in PowerShell 5.1 and in 7, after the repair below.
- Found on the way, and so in 0.2.133 and later (row 101, released on its own): a command that runs inside `~/.claude` and names only `rules/...` was not looked at there, so `rm rules/gateway.md` went through in ask mode, with
  or without the variable. Git Bash's script refuses it. One line in `win/secret-guard.ps1` asks the same question as bash now, and a check holds it.

## The count

`run.yml`, on GitHub's machines, once. A job that ends by a fault of the machine, before it has measured anything, is run again; nothing else is. It checks first that what runs is CHANGE's plugin.

- `test_config_dir.py` on Linux, macOS and Windows with Git Bash, and on Windows with `--powershell 5.1` and `7`; and once on Linux against the plugin of BASE, without the change.
- `app.py`, `loads.py` (also with `outside`) and `cost.py` on Linux and macOS, with the Claude Code that npm gives that day; its version is told. `cost.py` on Windows with Git Bash is told and not judged.
- Every script check: `checks.yml`, started by hand on the same commit.

## What follows, fixed beforehand

It is released when all of these hold, and otherwise stays out:

1. every check of `test_config_dir.py` passes on all five, and without the change at least one fails for each of: the save, the guard, the no in ask mode. If none fails there, the run did not put the repair to the test, and
   the limit does not hold;
2. `app.py` says ok in 24 of 24 on both systems, and `loads.py` says 4 of 4 on both, for a repo inside and outside the home folder: the note is in the main session and in the subagent, with the variable and without;
3. `cost.py`: with the variable unset the hook takes at most 2 ms longer than an empty shell at the median, on both systems;
4. every script check passes. Only the number of checks in the changelog may be off: it is written at the release.

## What it cannot show

- **Not tested at all: a real Claude Code on Windows with the variable set.** The scripts are run there as Claude Code starts them, in Git Bash and in both PowerShells, and `app.py` and `loads.py` run only on Linux and
  macOS. So whether the new filters in `hooks.json` match a Windows path there is not known: if they did not, a made-up key written by a file edit into that folder would go through. The known limits say so at the release.
- Any real user's two setups side by side.
- Whether a real model asks about the old notes in the words it is given.

## Result: it did not pass (2026-12-26, commit b4722244, runs 51889876628 and 51889874727, each once)

**Condition 4 failed, so the change stays out.** Conditions 1 to 3 hold. Nothing was run again.

1. Holds. `test_config_dir.py`: 100 of 100 on Linux and on macOS, 86 of 86 on Windows with Git Bash, 76 of 76 in PowerShell 5.1 and in 7. Without the change 71 of 100 failed, 8 of them for the save, 9 for the guard, 8 for the no in ask mode.
2. Holds. `app.py` 24 of 24 and `loads.py` 4 of 4 inside and outside the home folder, on Linux and on macOS, Claude Code 2.1.358.
3. Holds. With the variable unset the hook took 0.9 ms on Linux and 7.5 on macOS, an empty shell 1.0 and 7.6. Told only: 23.6 and 24.0 on Windows with Git Bash.
4. **Does not hold.** Of the script checks, two failed besides the number in the changelog (it says 1,540, 1,554 ran), which was allowed:
   - `test_hook_text.py`, on Linux, macOS and Windows. It writes a made-up key into `~/.claude` and wants every hook text for a file edit to stop it. The new text is for the folder the variable names and ends at once when the
     variable is unset, as planned, and the test does not set it. The other texts stopped the key. So the test did not know the new text. It had not been run before the count, and should have been.
   - `test_sync.py`, part 3 of 5 on Windows: one of 18 places where a sync is killed in the middle. The notes on the computer that is shown were whole; the last of the four syncs that follow gave no answer at all, not even an error.
     The cause is not known. Five runs of that section on Linux with the change and five without it passed, 27 of 27 each.

What failed is not judged anew here. A second count needs a plan of its own, before it runs.
