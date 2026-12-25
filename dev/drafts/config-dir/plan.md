# Experiment 329, draft plan: the plugin works in the folder CLAUDE_CONFIG_DIR names (row 87)

It goes to `main` before the deciding run, which is judged once. The looks below are not that run. It is for the version after 0.2.138, and is counted only after 320, 321, 323, 326 and 328, because it changes
the same files; the join of all of them is the base, and its commit is written here before the run.

## What was wrong

With `CLAUDE_CONFIG_DIR` set, Claude Code loads notes and skills from that folder alone. The plugin used `~/.claude`: "Saved:" was shown and the note never came back. The secret guard did not watch the real
folder, and since 0.2.132 the note command in ask mode did not find the record of what the user said, and took Claude's word for a yes.

## The change, in two commits

1. The folder is worked out in one place (`lib/config-dir.sh`, `$CONF` in `win/si.ps1`): a slash at the end, a link, a blank, a relative path. The settings come over once. Notes in `~/.claude` stay there; the user
   is asked, and a yes copies them (`lib/old-notes.sh`).
2. The guard, the lock of ask mode, the trial of a new skill, and ten more entries in `hooks.json`: Claude Code cannot fill in a variable in a hook's filter, so they match any folder named `rules`, `skills` or
   `self-improve` and a `projects/<name>/memory`, and end at once when the variable is unset. **The first commit must not be released without the second**: notes would be saved where the guard does not look.

## Seen before the plan (looks, not counted; Linux, Claude Code 2.1.358, a stand-in for the model)

- `dev/test_config_dir.py`: 99 of 99 with the change, 29 of 99 with the join ffead965.
- `loads.py`: the saved note reaches the model in the main session and in a subagent, with the variable and without. Without the change it does not when the variable is set.
- `app.py`: 24 of 24. With the variable a made-up key was stopped in four of four kinds of folder, and with it or without it an edit of any other file starts no hook.
- `cost.py`: with the variable unset an edit in a folder named `rules` starts one more shell, 1.3 ms, as long as an empty one; with it set 8.3 ms. In this repo 19 of 2,135 files lie in such folders, among the
  93,303 files of the programs on the test computer 499 (307 of them rules of ESLint).
- **Not run at all: the PowerShell scripts.** There is no PowerShell on that computer.

## The count

On GitHub's machines, on the join: `test_config_dir.py` on Linux, macOS and Windows, and with `--powershell 5.1` and `7`; `app.py`, `loads.py` (also with `outside`) and `cost.py` on Linux and macOS; `cost.py` on Windows with
Git Bash, told and not judged; every script check.

## What follows, fixed beforehand

It is released when all of these hold, and otherwise stays out:

1. every check of `test_config_dir.py` passes everywhere, and without the change at least one fails for each of: the save, the guard, the no in ask mode;
2. `app.py` says ok in 24 of 24 on both systems, and `loads.py` finds the note in the main session and in the subagent, with the variable and without;
3. `cost.py`: with the variable unset the hook takes at most 2 ms longer than an empty shell at the median;
4. every script check passes. Only the number of checks in the changelog may be off: it is written at the release.

## What it cannot show

- A real Claude Code on Windows with the variable set, and any real user's two setups side by side.
- Whether a real model asks about the old notes in the words it is given.
