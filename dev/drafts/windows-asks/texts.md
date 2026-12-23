# Texts for the release

## Changelog

> ### Windows without Git Bash: ask mode holds there too, and a repo's `AGENTS.md` stays loaded
> - **What was missing.** Two changes of earlier versions did not reach Windows without Git Bash. In ask mode Claude could still change a line you had told it without your answer. And the first note for a repo switched off that repo's own `AGENTS.md`.
> - **Now** both work there as everywhere else. A script refuses to change what you told until you have answered, also when Claude edits the file by hand. A new `CLAUDE.local.md` begins with `@AGENTS.md`.
> - **In Copilot** on Windows the lock is weaker, because Copilot keeps no record that a script could read. The note command needs your answer there too, but it has to believe Copilot what you said, and a change to the file by hand is not checked. Passwords and keys are checked as before.
> - **What it costs.** In ask mode a change to your notes is checked about a tenth of a second longer there. Otherwise it is at most 10 thousandths.
> - **What you can do.** Nothing. Notes saved before this version are not changed.
> - **The evidence.** Experiment 253: <numbers of the counted run>.
> - **Not covered.** No real model was run on such a computer. The lock knows the usual ways to change a file; some of PowerShell's own, such as `del`, `Rename-Item` or `[IO.File]::Delete`, get past it.

## docs/limits.md, docs/copilot-windows.md

Are on the branch: the sentence "is not there yet" is out, what the lock does and misses is in the line on Windows without Git Bash, and the lines on ask mode and on `AGENTS.md` no longer leave Windows out. `docs/copilot-windows.md` has a new point under "What does not work in Copilot".
The changelog of 0.2.132 says "still missing"; that was true of 0.2.132 and stays.

## README.md, docs/reference.md, dev/IMPROVEMENTS.md

Nothing to change. Row 2 of the list (Windows without Git Bash) was done in 0.2.131.

## For whoever changes the lock later

A rule changed in `lib/own.sh` has to be changed in `hooks/win/own.ps1` too. `python dev/test_windows.py locks` fails otherwise, on GitHub's Windows machine.
