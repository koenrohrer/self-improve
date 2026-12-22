# Texts for the release

## Changelog

> ### Windows without Git Bash: ask mode holds there too, and a repo's `AGENTS.md` stays loaded
> - **What was missing.** Two changes of earlier versions did not reach Windows without Git Bash. In ask mode Claude could still change a line you had told it without your answer. And the first note for a repo switched off that repo's own `AGENTS.md`.
> - **Now** both work there as everywhere else. A script refuses to change what you told until you have answered, also when Claude edits the file by hand. A new `CLAUDE.local.md` begins with `@AGENTS.md`.
> - **What you can do.** Nothing. Notes saved before this version are not changed.
> - **The evidence.** Experiment NNN: <numbers of the counted run>.
> - **Not covered.** No real model was run on such a computer. The lock knows the usual ways to change a file; some of PowerShell's own, such as `del`, `Rename-Item` or `[IO.File]::Delete`, get past it.

## docs/limits.md

Line that begins `- **Windows without Git Bash.**`. Old:
> (experiment 231). Not checked:

New:
> (experiment 231). Since 0.2.N ask mode's lock on lines you told and the `@AGENTS.md` line work there too, with the same answers as elsewhere (experiment NNN); like the bash lock it misses `del`, `Rename-Item`, `New-Item -Force` and `[IO.File]::Delete`. Not checked:

Line that begins `- **A repo with an `AGENTS.md`.**`, end. Old:
> an `AGENTS.md` in a folder further up (Claude names it and the setting), and Windows without Git Bash.

New:
> and an `AGENTS.md` in a folder further up (Claude names it and the setting). On Windows without Git Bash since 0.2.N.

## docs/reference.md, README.md, dev/IMPROVEMENTS.md

Nothing to change.

## For whoever changes the lock later

A rule changed in `lib/own.sh` has to be changed in `hooks/win/own.ps1` too. `python dev/test_windows.py locks` fails otherwise, on GitHub's Windows machine.
