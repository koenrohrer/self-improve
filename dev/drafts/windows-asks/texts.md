# Texts for the release

## For 0.2.132, which does not have this yet

In the changelog entries of ask mode's lock (experiments 235 and 242), under "Not covered":
> **On Windows without Git Bash this lock is still missing.** In ask mode Claude is told to ask you first, and the note command writes nothing without `--ok`. But no script checks there that you really agreed before a line you told is changed or removed, neither in Claude Code nor in Copilot. "undo that" takes such a change back, unless Claude edited the file by hand. In Claude Code you get the lock now if you install Git for Windows; in Copilot you do not.

In `docs/limits.md`, at the end of the line that begins `- **Windows without Git Bash.**`:
> Ask mode's lock on lines you told (0.2.132) is not there yet: Claude is told to ask first, but no script checks it.

Its line on `AGENTS.md` already says that Windows without Git Bash is not covered; that stays true in 0.2.132.

## Changelog

> ### Windows without Git Bash: ask mode holds there too, and a repo's `AGENTS.md` stays loaded
> - **What was missing.** Two changes of earlier versions did not reach Windows without Git Bash. In ask mode Claude could still change a line you had told it without your answer. And the first note for a repo switched off that repo's own `AGENTS.md`.
> - **Now** both work there as everywhere else. A script refuses to change what you told until you have answered, also when Claude edits the file by hand. A new `CLAUDE.local.md` begins with `@AGENTS.md`.
> - **In Copilot** on Windows the lock is weaker, because Copilot keeps no record that a script could read. The note command needs your answer there too, but it has to believe Copilot what you said, and a change to the file by hand is not checked. Passwords and keys are checked as before.
> - **What you can do.** Nothing. Notes saved before this version are not changed.
> - **The evidence.** Experiment NNN: <numbers of the counted run>.
> - **Not covered.** No real model was run on such a computer. The lock knows the usual ways to change a file; some of PowerShell's own, such as `del`, `Rename-Item` or `[IO.File]::Delete`, get past it.

## docs/limits.md

Line that begins `- **Windows without Git Bash.**`. Old:
> (experiment 231). Not checked:

New:
> (experiment 231). Since 0.2.N ask mode's lock on lines you told and the `@AGENTS.md` line work there too, with the same answers as elsewhere (experiment NNN); in Copilot the answer is taken as Copilot gives it, and changes by hand are not checked; like the bash lock it misses `del`, `Rename-Item`, `New-Item -Force` and `[IO.File]::Delete`. Not checked:

Line that begins `- **A repo with an `AGENTS.md`.**`, end. Old:
> an `AGENTS.md` in a folder further up (Claude names it and the setting), and Windows without Git Bash.

New:
> and an `AGENTS.md` in a folder further up (Claude names it and the setting). On Windows without Git Bash since 0.2.N.

## docs/reference.md, README.md, dev/IMPROVEMENTS.md

Nothing to change. `docs/limits.md`: take the sentence "Ask mode's lock on lines you told (0.2.132) is not there yet ..." out again.

## docs/copilot-windows.md

In "What does not work in Copilot", a new point:
> - If you chose to be asked first: Copilot is told to ask before it changes something you told it, and the command that saves needs your answer. But nothing can check there what you really said.

## For whoever changes the lock later

A rule changed in `lib/own.sh` has to be changed in `hooks/win/own.ps1` too. `python dev/test_windows.py locks` fails otherwise, on GitHub's Windows machine.
