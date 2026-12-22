# Experiment 225: Windows without Git Bash

Written and committed, with the variant patch and the probe, before the counted run. Item 2 of `dev/IMPROVEMENTS.md`.

## Question

Without Git Bash, Claude Code runs hooks in PowerShell, which cannot read the plugin's: there are no rules at the start of a session and no secret guard. The change gives each hook a second part for PowerShell. Do install, save, load, guard and undo work there now, does the PowerShell guard stop all that the bash guard stops, and does nothing change where there is a bash?

## Arms

- **r:** 0.2.133. **v:** `E225-variant.patch`: every command in `hooks/hooks.json` keeps its bash text, word for word, with one line in front and the PowerShell part behind an `exit`. New are three scripts in `hooks/win/`: the guard's rules, the guard, and the commands `note`, `history`, `undo`, `pause` and `resume` with the texts for the start of a session and for a request. No bash script is changed. In the doctor skill two lines on a missing Git Bash are corrected.

## Seen before the plan

The change was built against these same tests, so they are not new to it. The trials below ran with the narrower rule for user ids of experiment 219 in both guards. That rule was not released, so it was taken out of `hooks/win/find-secret.ps1` as well before this plan was pushed. With SEED 1 to 7, 21 and 31 to 35, on GitHub's machines:

- Of 90,000 made-up lines on an older base bash refused 25,472, and PowerShell let none of them through. In 3,590 steps on notes each PowerShell answered otherwise than bash 12 times, always for a fact that came again with an accented letter in capitals. The test leaves those out since.
- Three faults were found and repaired on the way: a slip in two patterns let 11 of 1,151 refused lines through; a line end inside a fact could add an entry to the history; a repo switched off was not off when it was reached through a link.
- An earlier form of this probe, with SEED 31 and 32, met conditions 1 to 5 and 7 on Windows with and without Git Bash, Ubuntu and macOS, although one hook on a Mac came within 1 ms of the limit; since then each is timed 40 times and not 20. In its present form, with SEED 35, it met conditions 1 to 7 on the same four. The user's Mac was left out. Of 22 checks in the real app v passed 22 and r 6, which need no hook.

## Counting

`E225-probe.py <plugin of r> <plugin of v>`, with the tests of v in `dev/` beside its plugin. No model and no account.

1. **Every system with a bash** (Windows Server 2025 with Git Bash, Ubuntu 26.04, macOS 15, the user's Mac): which files differ; whether each hook of v begins with the whole hook of r; whether that part alone and the whole text give the same output, error text and exit code in every shell there, with the plugin in place and gone, in two languages of the terminal; the time of three hooks, 40 times each, the arms taking turns.
2. **Windows with Git Bash:** the cases of `dev/test_secret_guard.py`, 8,000 made-up lines, 8,000 lines of this repo and 40 long texts through the guard's rules in bash and in both PowerShells; 12 rounds of random steps on notes (save, replace, remove, undo, history), in bash, in PowerShell, and taking turns.
3. **Windows with every bash taken away:** install, save, load, guard and undo of v by its real hook commands, in PowerShell 5.1 and 7; the file with the check for secrets broken in six ways (gone, empty, cut off, dying, one rule that fails, one that always says no), with four saves each; then r and v in the real Claude Code of that day, with a stand-in for the model that asks for a fixed list of tool calls.

SEED 2221, 2222 and 2223 on each of the five machines: 15 runs. What a list needs to hold is put into it and not drawn: all 161 lines of the guard's own tests stand in front of the made-up lines, every second long text has a password, and each of the 12 rounds on notes begins with a save, a save with a check, a replacement, the history, a removal, an undo and a secret, by turns in bash and PowerShell.

## What follows, fixed beforehand

**Released as 0.2.134** if all of these hold in every run:
1. in v only `hooks/hooks.json` and the two lines of the doctor skill differ from r, beside new files in `hooks/win/`; every hook begins with the whole hook of r and has the same settings; the two texts do the same in every shell;
2. none of the three hooks takes more than 5 ms longer than with r, on Windows 10 ms;
3. no text that bash refuses gets through in PowerShell, and each text that only PowerShell refuses has a known reason: a blank that is not a plain one, or changes between letters and digits, which bash misses by a slip;
4. no step on notes gives another answer or another file than in bash;
5. v passes every check without a bash, and all 22 in the app; r stops none of the three writes of a made-up key there, otherwise the cause is not the one above;
6. with the check broken in any of the six ways nothing is saved, in the words of the bash script, unless the user switched the guard off; the rules still arrive and a line can still be removed;
7. the guard and the request hook take less than one second each in PowerShell, as medians: their limits are 10 and 5 seconds;
8. every script check passes on Ubuntu, macOS, the user's Mac and Windows; the count in the changelog is written with the release and is left out here.

## What this cannot show

- Whether Claude uses the PowerShell form of a command that a skill writes for bash. A paragraph of 102 words at the start of a session tells it to; no model has read it.
- Windows 10 and 11: GitHub has Windows Server.
- A computer whose administrator limits what PowerShell may do. Only the plain case, scripts blocked, is tested: the rules arrive, with a sentence that nothing checks for secrets.
- How many people use Claude Code on Windows without Git Bash.

## A second experiment, not run: it needs the owner's yes

Sessions with a real model on Windows without Git Bash: tell it a fact in automatic mode, ask to undo it, ask to pause, and ask for the digest. Counted: whether it runs `si.ps1` with the right command, whether it writes the note file by hand instead, and whether it says in one line that the digest needs Git for Windows. It needs an account on a Windows machine, and GitHub's have none.

## Result

Run on 2026-12-22 on GitHub's machines (run 51115653726) and on the user's Mac, after the plan was pushed (`data/e225_windows_without_git_bash.json`), side by side with six others. 15 runs, twelve of them counted by the judge's list and three with every bash taken away. PowerShell let through none of the texts that bash refuses. The first start on the user's Mac broke off before it measured anything, because the test files were not unpacked beside the plugin; it was started again with the same seeds. Every condition holds. **Not released all the same:** the variant stood on experiment 221, which failed, and the commit with the plans says that what stands on a failed one is not released from that run. It is counted again on a base without 221, as experiment 231.
