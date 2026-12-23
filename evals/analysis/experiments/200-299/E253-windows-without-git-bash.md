# Experiment 253: ask mode and AGENTS.md on Windows without Git Bash

**Counted:** r is `b9739772`, v is `8b80d75c` (branch `side/stack-133b`, one commit per change), run from the joint state `fc0400c1`. Paths under `dev/drafts/windows-asks/` are paths there; the same files lie here in `E253-set/`, and what changes from r to v in `E253-variant.patch`. Counted side by side with the other changes of 0.2.133.

Written and committed, with the variant patch and the probe, before the counted run. Follows experiments 231, 232, 235, 239, 240 and 242, and stands on the 30 seconds of `dev/drafts/guard-time-limit`, as experiment 252. The commits of `side/stack-133` are counted, one per change of 0.2.133.

## Question

Experiments 232 and 235 changed the bash scripts only. On Windows without Git Bash the first note for a repo therefore still switches off its `AGENTS.md`, and in ask mode a line the user told can still go without their answer. Does the PowerShell form now do both with the same answers as bash?

## Arms

- **r:** b9739772, 0.2.132 with the 30 seconds. **v:** 8b80d75c, the commit behind it:
  - `hooks/win/own.ps1` is new: `lib/own.sh` in PowerShell. `si.ps1` asks it for `note` and `undo`, `secret-guard.ps1` for a file changed by hand.
  - `si.ps1` puts `@AGENTS.md` into a new `CLAUDE.local.md`, with the words of bash.
- No bash script and no entry of `hooks.json` is changed. An unfiltered entry for the PowerShell tool was tried and taken back: the five filters there start the guard for every way to write a file (`dev/drafts/windows-guard-gap/result.md`).
- As in bash since experiment 241, a session in ask mode does not write `page-edits.md` or look up `page.key`: what comes from the notes page counts as the user's answer.
- **Copilot in VS Code** starts the same scripts (experiment 240) and keeps no record that the lock could read. There the answer that the command names (`--answer`) is taken as given, as the bash script does for other apps. For that, the start of a chat leaves the mark that a session of Claude Code leaves, valid for a year. A file changed by hand is not looked at there: nobody could say what the user agreed to, so each change would be refused for good. The check for secrets is the same as before.
- One answer differs from bash on purpose: a fact that is piped into the note command, and the command's options, are left out before the command is looked at. Bash leaves them in for the PowerShell tool, because it does not know that shell's quotes. Without Git Bash every note is saved that way, and "the .env file" in a note would be refused.

## Seen before the plan

The change was built against these same tests, so they are not new to it. On GitHub's Windows machines, on 2026-12-22, with seed 1, with 44 before the changes for Copilot, with 45 on the state with experiment 242, and with 46 on `side/base-245`:

- With 45 and 46 every condition below was met. 524 cases of a user who is asked and 326 of a file changed by hand got the same answer as in bash in both PowerShells; 289 and 292 steps on notes gave the same files. v passed 30 of 30 checks in the real Claude Code and 14 of 14 in VS Code's Copilot, with PowerShell 7 and without. With r none of four told lines was kept in Claude Code, and the `AGENTS.md` was no longer loaded.
- On the base of 0.2.133 with seed 54, r with the 30 seconds and v with both changes: again every condition was met (`locks` 9 of 9, `both` 997 of 997 in 332 seconds, `alone` 677 of 677, Copilot's hooks 616 of 616, the real Claude Code 30 of 30, VS Code 14 of 14 twice).
- **Together with the 30 seconds**, same seed, six machines, slowed by 12 to 22 seconds, against 0.2.132: a note the user told was lost in 36 of 36 writes in r and in 0 of 36 in v; a key got in 36 of 36 and 0 of 36 times. In ask mode v then refused 12 of 36 harmless new notes, all by a shell command, as "more than could be checked in time". Past 30 seconds everything went through in both.
- What the lock costs, without Git Bash, one harmless new note, 24 pairs on each of six machines: 6 to 10 ms more where nobody is asked, 87 to 129 ms more in ask mode (358 to 549 ms before). The 30 seconds alone changed nothing (-2 to 10 ms).
  In the trial with seed 54 the same write took 88 and 182 ms longer in v, with 12 writes per arm; the paired measurement did not confirm that.
- Of 21 commands of the PowerShell tool that lose a line 12 are refused, by bash's rules and so by these. Not refused: `del`, `ri`, a name set with blanks around `=`, `Rename-Item`, `Copy-Item` onto the file, `[IO.File]::Delete`, a list piped into `Remove-Item`, `New-Item -Force`. Of 6 that keep it none is refused.
- Medians with 44, 45 and 46: a call refused in ask mode 616, 771 and 813 ms in PowerShell 5.1 and 638, 810 and 840 in 7; the guard 392, 501 and 530, and 444, 582 and 596; the request hook 396, 520 and 525, and 440, 566 and 590. A command of 40 KB takes 1.0 to 1.4 seconds.
- `both` took 671 seconds with 46, with 24 rounds of steps. It has 12 now, so that it stays under 10 minutes.
- Faults found and repaired on the way: curly quotes, which PowerShell takes for straight ones, `--%`, behind which no quote counts, and a tab or Windows line end behind a wildcard each opened a way round the lock. All are cases of `locks` now. The last one is in the bash script of experiment 239 as well (tab only since its repair), told to that session.
- `'x' > file` first got past the lock in the app and was put down to the guard's filters. That was wrong: the rule for `>` did not know a path with a blank in it (repaired in experiment 239, and here).
- **Trial of the count itself** ([run](https://github.com/koenrohrer/self-improve/actions/runs/51228469000), seeds 8471 to 8473, the commits of the stack, `run.yml` and `judge.py`): every condition held. `locks` 5,100 cases and `both` 908 steps, none different; Copilot's hooks 1,848 of 1,848, the real Claude Code and VS Code passed; medians 502 and 574 ms for the guard, 504 and 578 for the request, 795 and 805 for a refused call (PowerShell 5.1 and 7).
  Slowed down: r lost 108 of 108 told lines, v 0 of 144. v refused 36 of 108 harmless new notes in ask mode when slowed, all by a shell command. The longest job took 18 minutes.

## Counting

`probe.py <plugin of r> <plugin of v>`, from a copy of v with its tests. No model and no account. `run.yml` holds the jobs, `judge.py <folder>` reads the logs, those of `checks.yml` too, and applies the conditions below.

1. **Every system,** on the six machines of point 8: which files differ, and which entries of `hooks.json`.
2. **Windows with Git Bash, `locks`:** cases of ask mode through the bash functions and those of both PowerShells: every wording of the user that `dev/test_si.py` has, 400 mixtures of them, with messages in parts, several questions in one dialog and copies in the record; every shell command there, 27 commands of the PowerShell tool, 200 made-up edits. Apart from these, against what is known and not against bash: 4 harmless notes and 16 ways round the lock.
3. **Windows with Git Bash, `both`:** the guard's rules and 12 rounds of steps on notes, in bash, in PowerShell and taking turns; every second round in ask mode, over six kinds of repo with and without an `AGENTS.md`.
4. **Windows with every bash taken away, `alone`:** v by its real hook commands in PowerShell 5.1 and 7, with `own.ps1` broken in four ways.
5. **There, `app`:** r and v in the real Claude Code of that day, with a stand-in for the model that asks for a fixed list of tool calls.
6. **There, `copilot`:** v by the commands of Copilot's own hook file, in both PowerShells: all checks of experiment 240, and ask mode.
7. **There, `vscode`:** r and v in VS Code's Copilot of that day with a stand-in for the model, once with PowerShell 7 and once without it.

8. **The same six machines as the time limit, `ask mode` of `dev/drafts/guard-time-limit/probe.py`:** r is 0.2.132 here (e7b3e2cb), v has both changes (8b80d75c). Ubuntu 24.04 and 26.04, macOS 15, Windows Server 2025 with Git Bash, with PowerShell 7 and with 5.1. A note the user told is written over while the check is slowed down on purpose.

SEED 8461, 8462 and 8463 on each machine.

## What follows, fixed beforehand

**Released in 0.2.133** if all of these hold in every run:
1. only the files named above differ;
2. no case of `locks` gets another answer than in bash, and cases that are agreed to, refused and let through are all there; the 4 harmless notes pass and the 16 ways round are refused;
3. no step of `both` gives another answer or another file than bash, and no text that bash refuses gets through;
4. `alone`: no change that was not agreed to is written, each that was agreed to is; with the lock broken in any of the four ways nothing is written; the four kinds of repo are right;
5. `app`: v passes every check; r does not keep all four told lines and loses the `AGENTS.md`, otherwise the cause is not the one above;
6. `copilot` and `vscode`: v passes every check. A told line is not changed without an answer, is changed with one, and a change by hand is not refused; a key is refused; a session of Claude Code gets nowhere with the id of a Copilot chat;
7. as medians of the three seeds, in each PowerShell: the guard, the request hook and a call refused in ask mode take less than one second each;
8. `ask mode`: v loses no told line when slowed by less than 30 seconds, in any shell; r loses every one that is slowed;
9. every script check passes; the count in the changelog is written with the release and is left out here.

## What this cannot show

- Whether Claude or Copilot asks, waits and passes the answer on there. No model was run. In Copilot nothing checks that the answer was given: a model that makes one up is believed.
- Commands that lose a line in a way the bash rules do not know, such as `[IO.File]::Delete` or `$f = '…'; Remove-Item $f`. The PowerShell form has the same rules on purpose. `locks` prints how many of its commands are stopped.
- A computer on which the hook takes longer than its 30 seconds: Claude Code then cancels it and runs the call, and the lock is skipped with it. With seed 45, when the limit was 10, r stopped 3 of 4 writes once; the cause was not found, and in 256 more writes it did not come back.
- Windows 10 and 11, and a computer whose administrator limits PowerShell.

## Result

Counted on 2026-12-22 and 2026-12-23 with the other changes of the version ([run](https://github.com/koenrohrer/self-improve/actions/runs/51245053330)), judged once with `judge.py`:

```
condition 1: yes, 18 runs
condition 2: yes, 5100 cases, 0 different
condition 3: yes, 894 steps, 13290 texts
condition 4: yes, 24 changes not agreed to, 0 written
condition 5: yes, told lines kept in r 0 0 0 0 0 0, in v 4 4 4 4 4 4
condition 6: yes, 1848 of 1848 checks, VS Code failed 0 of 84
condition 7: yes, PowerShell 5.1, guard 511 ms, PowerShell 5.1, request 514 ms, PowerShell 5.1, refused 792 ms, PowerShell 7, guard 560 ms, PowerShell 7, request 563 ms, PowerShell 7, refused 821 ms
condition 8: yes, told lines lost in v 0 of 144, in r when slowed 108 of 108
condition 9: yes, 46 of 46 jobs
ALL HOLD
```

**released in 0.2.133**.
