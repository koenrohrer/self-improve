# Draft: Experiment <number>: Windows without Git Bash

A draft by the side session that built the change. The first session gives it a number, checks it, commits it before the counted run, and runs it.

## Question

Without Git Bash the plugin does nothing on Windows: PowerShell cannot read the hooks, so there are no rules at the start and no secret guard. The change gives each hook a second part for PowerShell. Do install, save, load, guard and undo work there now, does the PowerShell guard stop all that the bash guard stops, and does nothing change where there is a bash?

## Arms

- **r:** the version before the change. **v:** the same with the branch `side/windows` merged.

## Seen before the plan

The branch was built against these same tests, so they are not new to it: `dev/test_windows.py` with SEED 1 to 7 and `dev/test_windows_app.py`, on GitHub's Windows machine. Of 90,000 made-up lines bash refused 25,472 and PowerShell let none of them through. In 3,590 steps on notes each PowerShell gave another answer than bash 12 times, always for a fact that came again with an accented letter in capitals; the test leaves those out since. The first run found that a slip in two patterns let 11 of 1,151 refused lines through, and that a line end inside a fact could add an entry to the history. Both were fixed before the other runs. The case of the hooks of r in PowerShell was seen too: they do not run.

## Counting

On GitHub's machines, Claude Code in the version of that day, no model and no account:

1. `dev/test_windows_app.py`, every bash taken away: three runs of v. Three runs of r, with the `plugin/` folder of r under the test of v. Counted: whether the rules arrive, whether the guard stops the three writes of a made-up key, whether a note is saved, taken back, and loaded by the next session.
2. `dev/test_windows.py alone`, every bash taken away: three runs of v.
3. `SEED=<seed> N=15000 SEQ=50 dev/test_windows.py both`, with Git Bash: three seeds nobody has used, written here before the run. Counted: texts that bash refuses and PowerShell lets through; texts that only PowerShell refuses, each with its reason; steps of save, replace, remove, undo and history after which an answer or a file differs.
4. `dev/test_hook_text.py` on Ubuntu 26.04 and 24.04, macOS 15, Windows with Git Bash, and the user's Mac: the old and the new text of every hook, in every shell there.

## What follows, fixed beforehand

**Released** if all of these hold in every run:
1. v passes every check of 1 and 2, with PowerShell 7 and with 5.1;
2. r brings no rules and stops none of the three writes: otherwise the cause is not the one above;
3. no text that bash refuses gets through in PowerShell, and each text that only PowerShell refuses has one of the two known reasons: a blank that is not a plain one, or changes between letters and digits, which bash misses by a slip (the test tries both reasons on bash itself);
4. no step gives another answer or another file than bash;
5. every hook gives the same output and exit code as before in every shell of 4;
6. the median of the guard and of the prompt hook that `alone` prints is under one second each: the limits in `hooks.json` are 10 and 5;
7. every script check passes on Ubuntu, macOS, the user's Mac and Windows.

If only 3 fails, the rule that differs is repaired and the whole count is run again with new seeds, once.

## What this cannot show

- Whether Claude uses the PowerShell form of a command that a skill writes for bash: no model runs. The line at the start of a session tells it to.
- A computer whose administrator allows signed scripts only, or that limits what PowerShell may do. There the rules still arrive, with a sentence that nothing checks for secrets. Only the plain case, scripts blocked, is tested.
- Windows 10 and 11: GitHub has Windows Server.
- How many people use Claude Code on Windows without Git Bash.
