# Experiment 215: the plugin's folders in any capitals, and a line break in a check

## Question

On a Mac and on Windows `.Claude/Rules` and `.claude/rules` are one folder. The secret guard knows only the second spelling, so a secret written through another one lands in the notes. And `note --found "<check>"` writes a line break in the check into the note
file, so that the text behind it becomes a line of its own, also one that says "told by user". Can both be closed without refusing or changing anything else?

## Arms

- **r:** 0.2.127. **v:** `E215-variant.patch`. The guard compares its folders without regard to capitals, in all three places where it looks at a path. `hooks.json` also calls it for shell commands that contain `.Claude`, `.CLAUDE` or `claude.local.md`; for files it was called already. Control characters in a
  check become blanks.

## Seen before the plan

Both faults were found by the session that wrote the PowerShell scripts, and were seen again on 0.2.124. In a trial on GitHub's machines with Claude Code 2.1.354 the app called the guard for a file in any spelling of the folder, but for a shell command only in the spelling that `hooks.json` names; that is why the
file has six entries more. On the released version 10 of 13 writes of a secret in that trial went through, with v none. One small trial of the probe with SEED 3 on the user's Mac gave what the conditions ask.

## Counting

`E215-probe.py`, per seed: 60 times a made-up password written with `Write`, `Edit`, the shell or PowerShell into one of the five places the guard watches, in the usual spelling and in random other capitals, a harmless line there, and the password in five other folders with similar names; 30 saves with
`--found`, half of them with a line break and a planted line in the check; the time of three calls, 15 times each. SEED 2121, 2122 and 2123 on GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15 and on the user's Mac: 12 runs.
`E215-probe.py ... app`, once on each of the three GitHub systems: the real Claude Code with a stand-in for the model's server asks for 22 calls, among them 14 writes of a secret (3 in the usual spelling, 11 in others) and 4 plain notes, once with r and once with v.

## What follows, fixed beforehand

**Released as 0.2.128** if all of these hold:
1. in every run v refuses all secrets in both spellings, and refuses a harmless line or a write to another folder only where r does;
2. in every run no planted line is in any file with v, every fact is one line, and saves without a line break leave the same files as with r;
3. in every run a call for a note or a small command takes at most 3 ms longer, on Windows 10, and one with 260 KB at most 30 ms longer, on Windows 60;
4. in the app, on all three systems, with v no secret is on the disk and all 4 plain notes are;
5. the script checks pass on Ubuntu, macOS, the user's Mac and Windows; the count in the changelog is written with the release and is left out here.

## What this cannot show

How often a session writes such a path is not known; it was never seen in a real one. A shell command that spells the folder in yet another way (`.cLaude`) is not handed to the guard, and PowerShell's tool was not run in the app. On Linux, where `.Claude` is another folder, a secret written there is now refused too.

## Result

Run on 2026-12-22 on GitHub's machines (run 51089254115) and on the user's Mac, after the plan was pushed (`data/e215_any_capitals.json`). **Not released: condition 4 does not hold.** Conditions 1 to 3 hold in all 12 runs: v refused all 60 secrets in other capitals (r none), and no line was planted.

In the real app, on each of the three systems, 5 of 14 secrets were on the disk with v: 1 of 3 in the usual spelling, as with r, and 4 of 11 in others (r 11). All five were written by the shell command `echo ... > file`. Looked into afterwards, on Ubuntu and Windows with Claude Code 2.1.354 and 2.1.355: the app takes `> file` off a shell command before it compares it with the `if` of a hook. So a filter for `.claude` never matched `echo ... > note` or `cat > note`, and **the released guard did not see these commands in the usual spelling either**; `tee` and PowerShell it saw. Without the filter `echo >`, `echo >>` and `cat >` are refused. The trial before the plan had not shown this. Experiment 216 is the second attempt.
