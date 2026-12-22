# Experiment NNN: ask mode and AGENTS.md on Windows without Git Bash

Written and committed, with the variant patch and the probe, before the counted run. Follows experiments 231, 232, 235 and 239.

## Question

Experiments 232 and 235 changed the bash scripts only. On Windows without Git Bash the first note for a repo therefore still switches off its `AGENTS.md`, and in ask mode a line the user told can still go without their answer. Does the PowerShell form now do both with the same answers as bash?

## Arms

- **r:** 0.2.R, with experiments 234 to 239. **v:** `ENNN-variant.patch`:
  - `hooks/win/own.ps1` is new: `lib/own.sh` in PowerShell. `si.ps1` asks it for `note` and `undo`, `secret-guard.ps1` for a file changed by hand.
  - `si.ps1` puts `@AGENTS.md` into a new `CLAUDE.local.md`, with the words of bash.
- No bash script and no entry of `hooks.json` is changed. An unfiltered entry for the PowerShell tool was tried and taken back: the five filters there start the guard for every way to write a file (`dev/drafts/windows-guard-gap/result.md`).
- One answer differs from bash on purpose: a fact that is piped into the note command, and the command's options, are left out before the command is looked at. Bash leaves them in for the PowerShell tool, because it does not know that shell's quotes. Without Git Bash every note is saved that way, and "the .env file" in a note would be refused.

## Seen before the plan

@SEEN@

## Counting

`ENNN-probe.py <plugin of r> <plugin of v>`, from a checkout that has the tests of v in `dev/`. No model and no account.

1. **Every system:** which files differ, and which entries of `hooks.json`.
2. **Windows with Git Bash, `locks`:** cases of ask mode through the bash functions and those of both PowerShells: every wording of the user that `dev/test_si.py` has, 400 mixtures of them, with messages in parts, several questions in one dialog and copies in the record; every shell command there, 27 commands of the PowerShell tool, 200 made-up edits. Apart from these, against what is known and not against bash: 4 harmless notes and 16 ways round the lock.
3. **Windows with Git Bash, `both`:** the guard's rules and 24 rounds of steps on notes, in bash, in PowerShell and taking turns; every second round in ask mode, over six kinds of repo with and without an `AGENTS.md`.
4. **Windows with every bash taken away, `alone`:** v by its real hook commands in PowerShell 5.1 and 7, with `own.ps1` broken in four ways.
5. **There, `app`:** r and v in the real Claude Code of that day, with a stand-in for the model that asks for a fixed list of tool calls.

SEED 2381, 2382 and 2383 on each machine.

## What follows, fixed beforehand

**Released in 0.2.N** if all of these hold in every run:
1. only the files named above differ;
2. no case of `locks` gets another answer than in bash, and cases that are agreed to, refused and let through are all there; the 4 harmless notes pass and the 16 ways round are refused;
3. no step of `both` gives another answer or another file than bash, and no text that bash refuses gets through;
4. `alone`: no change that was not agreed to is written, each that was agreed to is; with the lock broken in any of the four ways nothing is written; the four kinds of repo are right;
5. `app`: v passes every check; r does not keep all four told lines and loses the `AGENTS.md`, otherwise the cause is not the one above;
6. as medians of the three seeds, in each PowerShell: the guard, the request hook and a call refused in ask mode take less than one second each;
7. every script check passes; the count in the changelog is written with the release and is left out here.

## What this cannot show

- Whether Claude asks, waits and passes the answer on there. No model was run.
- Commands that lose a line in a way the bash rules do not know, such as `[IO.File]::Delete` or `$f = '…'; Remove-Item $f`. The PowerShell form has the same rules on purpose. `locks` prints how many of its commands are stopped.
- Windows 10 and 11, and a computer whose administrator limits PowerShell.
