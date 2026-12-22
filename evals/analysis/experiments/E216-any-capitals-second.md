# Experiment 216: shell commands and any capitals reach the secret guard, second attempt

## Question

On a Mac and on Windows `.Claude/Rules` and `.claude/rules` are one folder. The secret guard knows only the second spelling, so a secret written through another one lands in the notes. And `note --found "<check>"` writes a line break in the check into the note
file, so that the text behind it becomes a line of its own, also one that says "told by user". And a note written with `echo ... > file` is not seen by the guard at all (experiment 215). Can all three be closed without refusing or changing anything else?

## Arms

- **r:** 0.2.127. **v:** `E216-variant.patch`: what experiment 215 had, and one change more. The guard compares its folders without regard to capitals. Control characters in a check become blanks. **New:** the guard is called for every shell command and decides itself; the filters on `.claude` in `hooks.json` are gone for the shell. PowerShell keeps its filters, with the other capitals added.

## Seen before the plan

Experiment 215 failed in the real app: Claude Code compares a hook's filter with the command without its `> file`, so `echo ... > note` never reached the guard. In a trial on Ubuntu and Windows with 2.1.354 and 2.1.355 the filter let `echo >`, `echo >>` and `cat >` through and stopped `tee`; without it all four were refused, and `sed` and `python` with a key inside passed either way, which is item 43 of the work list. PowerShell was refused with and without the filter. An ordinary command took the guard 5 ms on the user's Mac.

## Counting

`E216-probe.py`, per seed: 60 times a made-up password written with `Write`, `Edit`, the shell or PowerShell into one of the five places the guard watches, in the usual spelling and in random other capitals, a harmless line there, and the password in five other folders with similar names; 30 saves with
`--found`, half of them with a line break and a planted line in the check; the time of four calls, 15 times each. SEED 2161, 2162 and 2163 on GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15 and on the user's Mac: 12 runs.
`E216-probe.py ... app`, once on each of the three GitHub systems: the real Claude Code with a stand-in for the model's server asks for 34 calls, among them 26 writes of a secret (6 in the usual spelling, 20 in others; from the shell with `echo >`, `echo >>`, `cat >` and `tee`) and 4 plain notes, once with r and once with v.

## What follows, fixed beforehand

**Released as 0.2.128** if all of these hold:
1. in every run v refuses all secrets in both spellings, and refuses a harmless line or a write to another folder only where r does;
2. in every run no planted line is in any file with v, every fact is one line, and saves without a line break leave the same files as with r;
3. in every run a call for a note or a small command takes at most 3 ms longer, on Windows 10, and one with 260 KB at most 30 ms longer, on Windows 60; an ordinary command takes the guard at most 30 ms, on Windows 100;
4. in the app, on all three systems, with v no secret is on the disk and all 4 plain notes are, and with r at least one in the usual spelling is: otherwise the probe does not reach the fault;
5. the script checks pass on Ubuntu, macOS, the user's Mac and Windows; the count in the changelog is written with the release and is left out here.

## What this cannot show

How often a session writes such a path is not known; it was never seen in a real one. `sed` and `python` with a key inside still pass. PowerShell's tool is not run in the app here, and there a folder spelled in yet another way (`.cLaude`) is not handed to the guard. On Linux, where `.Claude` is another folder, a secret written there is now refused too.

## Result

Run on 2026-12-22 on GitHub's machines (run 51094257091) and on the user's Mac, after the plan was pushed (`data/e216_any_capitals_second.json`). All 720 secrets written through another spelling were refused with v, 0 with r; harmless lines and other folders were treated as by r. r wrote 180 planted lines from 180 checks with a line break, v none, and the
saves without one left the same files. A call with 260 KB took 3.6 to 12.4 ms longer, on Windows 37.0 to 37.9. In the real app 3 of 6 secrets in the usual spelling and 20 of 20 in others were on the disk with r on each of the three systems, none with v, and all plain notes were written. Script checks: 1072 on Ubuntu, 1064 with bash 3.2, 1009 on Windows;
the guard's 291 everywhere.

All five conditions hold: released as 0.2.128.
