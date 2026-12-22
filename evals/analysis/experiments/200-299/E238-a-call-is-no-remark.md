# Experiment 238: a key inside a program that a command runs, second attempt

Written and committed, with the variant patch and the probe, before the counted run. Item 43 of `dev/IMPROVEMENTS.md`.

## Question

The secret guard looks at shell commands that write to a notes file. When the command runs a small program, such as `open(...).write('- the token is ...')`, a key can pass that the same guard stops in a plain write. The list names the end of the text (`/'` and `')`) as the cause. Trials showed another one: the guard takes a name inside a bracket that is still open for a side remark, as in "API key id (not the key value) is ...", and the bracket of `write(` is still open too. Can the two be told apart without refusing one harmless command more?

## Arms

- **r:** 0.2.131 with the changes of experiments 234, 235, 236. **v:** `E238-variant.patch`: a name inside an open bracket is no remark when it stands inside a quote that is still open (`write('- token ...`, `sub(/old/, "token ...`, `['- token ...`). The same rule in the PowerShell version of the guard for Windows without Git Bash.

## Seen before the plan

Experiment 237 ran this with a narrower rule, a quote right behind the bracket, on 2026-12-22. It was not released: 94 of 100 commands were stopped in every run, 95 were needed. All six misses were `awk` commands, where the text stands behind a comma. Condition 3 did not hold for one seed either: v refused a line of `dev/test_si.py` that holds a made-up key inside a call. That line is meant to be refused; it counts as harmless in the older probe only because it is a line of this repo. So lines of the repo's own test files, which are full of made-up keys, no longer decide condition 3; they are reported. Both changes were made after seeing that run.

On the user's Mac, with the new rule: 100 of 100 of the commands of experiment 237 (a new seed), 69 and 71 of 72 of six other kinds, 20 of 20 of `SET=trial`; no harmless one refused. The commands, sentences and remarks of `SET=counted` are new and have not been run with v.

## Counting

`E238-probe.py`, per seed: first the older probe of experiment 207 as it is (lines with ids, 900 lines of this repo, times); then ten new kinds of command (`sed`, `perl`, four for `python`, `awk`, `node`, `php`, `ruby`), ten times each, with made-up keys of 20 to 40 characters in five sentences; then the same ten kinds with twelve harmless sentences each, 120 in all, and 20 plain notes with a remark in a bracket and an apostrophe or a quoted word. A sentence is used only if r stops it in a plain write to the same file: a key that passes everywhere is another fault, and says nothing about commands. How many were drawn is reported. SEED 2381, 2382 and 2383 on GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15 and on the user's Mac: 12 runs. CredData, both halves, once on Ubuntu 24.04.

## What follows, fixed beforehand

The owner has asked for several changes in one version. So this one comes out together with experiments 234, 235 and 236, which held in the run before, and with what is tested on top of them before the release. Each is stacked on the one before: if one does not hold, it and those behind it are left out and tested again.

**Released in 0.2.132** if all of these hold in every run:
1. v stops at least 95 of the 100 commands, and at least 8 of the 10 of each kind; r stops fewer than v;
2. of the 140 harmless texts v refuses none that r allows: its count is not higher, for no kind;
3. in the older probe v lets nothing through that r stops, and refuses no harmless line and, outside the repo's test files, no line of this repo that r allows;
4. on each system the median of the three seeds' differences, v less r, is at most 5 ms for each text (on Windows 10), and for the one of 30 KB at most 5%;
5. on each half of CredData v catches at least as many credentials as r and has at most 20 more false alarms;
6. the script checks pass on Ubuntu, macOS, the user's Mac and Windows, there also the comparison of the two versions of the guard; the count in the changelog is written with the release and is left out here.

## What this cannot show

A program can put a key together from pieces, read it from another file or write it encoded; a script that reads the command does not see that. The commands are made up.

## Result

Run on 2026-12-22 on GitHub's machines (run 51141677773) and on the user's Mac, after the plan was pushed (`data/e238_a_call_is_no_remark.json`). **Not released: condition 6 does not hold.** Conditions 1 to 5 hold in all 12 runs: v stopped 98 to 100 of 100 commands with a key (r 62 to 65), and of 140 harmless texts both refused the same 4.

Condition 6 asks for every script check. On Windows one of 1,171 failed, "six sessions writing ten notes each to one file lose none": 59 of 60 notes were in the file. The variant does not touch how notes are written. Measured afterwards on GitHub's Windows machines with six writers and heavy load: of 1,320 saves 1,319 were called saved, and every one of them was in the file; one was refused with "Not saved: another session is writing notes and did not finish. Try again.", which comes after about six seconds of waiting. The check had thrown the answers away and counted such a refusal as a loss. Now it tries again, as the answer says, and also checks that every note that was called saved is there.

Experiment 239 counts the same variant again.
