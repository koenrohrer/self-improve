# Experiment 237: a key inside a program that a command runs

Written and committed, with the variant patch and the probe, before the counted run. Item 43 of `dev/IMPROVEMENTS.md`.

## Question

The secret guard looks at shell commands that write to a notes file. When the command runs a small program, such as `open(...).write('- the token is ...')`, a key can pass that the same guard stops in a plain write. The list names the end of the text (`/'` and `')`) as the cause. Trials showed another one: the guard takes a name inside a bracket that is still open for a side remark, as in "API key id (not the key value) is ...", and the bracket of `write(` is still open too. Can the two be told apart without refusing one harmless command more?

## Arms

- **r:** 0.2.131 with the changes of experiments 234, 235, 236. **v:** `E237-variant.patch`: a bracket with a quote right behind it, with or without one letter between them (`write('`, `write(f"`), is a call and no longer hides what follows. The same line in the PowerShell version of the guard for Windows without Git Bash.

## Seen before the plan

With `SET=trial` on the user's Mac, SEED 1 and 2: of 30 commands r stopped 14 and 13, v 30 and 28; neither refused one of 12 harmless ones. A rougher trial with twelve commands and three seeds: `python` and `node` 58% before and 97% after, `sed`, `perl`, `awk` and `printf` 97% with both. Two other variants, which looked at each quoted piece on a line of its own, were dropped: they caught fewer and refused harmless `sed` commands with a path. The commands and sentences of `SET=counted` have not been run with v.

## Counting

`E237-probe.py`, per seed: first the older probe of experiment 207 as it is (lines with ids, 900 lines of this repo, times); then ten kinds of command (three for `sed` and `perl`, four for `python`, `node`, `ruby`, `awk`), ten times each, with made-up keys of 20 to 40 characters in five sentences; then the same ten kinds with twelve harmless sentences each, 120 in all. A sentence is used only if r stops it in a plain write to the same file: a key that passes everywhere is another fault, and says nothing about commands. How many were drawn is reported. SEED 2371, 2372 and 2373 on GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15 and on the user's Mac: 12 runs. CredData, both halves, once on Ubuntu 24.04.

## What follows, fixed beforehand

The owner has asked for several changes in one version. So this one comes out together with the others of the same run (experiments 234, 235, 236) and with what is tested on top of them before the release. Each is stacked on the one before: if one does not hold, it and those behind it are left out and tested again.

**Released in 0.2.132** if all of these hold in every run:
1. v stops at least 95 of the 100 commands, and at least 8 of the 10 of each kind; r stops fewer than v;
2. of the 120 harmless commands v refuses none that r allows: its count is not higher, for no kind of command;
3. in the older probe v lets nothing through that r stops, and refuses no harmless line and no line of this repo that r allows;
4. on each system the median of the three seeds' differences, v less r, is at most 5 ms for each text (on Windows 10), and for the one of 30 KB at most 5%;
5. on each half of CredData v catches at least as many credentials as r and has at most 20 more false alarms;
6. the script checks pass on Ubuntu, macOS, the user's Mac and Windows, there also the comparison of the two versions of the guard; the count in the changelog is written with the release and is left out here.

## What this cannot show

A program can put a key together from pieces, read it from another file or write it encoded; a script that reads the command does not see that. A key inside a list, `run(["echo", "token is ..."])`, and one inside a longer string prefix are not covered. The commands are made up.

## Result

Run on 2026-12-22 on GitHub's machines (run 51133555598) and on the user's Mac, after the plan was pushed (`data/e237_a_key_inside_a_program.json`). **Not released: conditions 1 and 3 do not hold.**

- Condition 1: v stopped 94 of 100 made-up commands with a key in every run, and 95 were needed (r 54 to 56). All six misses were `awk` commands, 4 of 10 stopped: there the text stands behind a comma, `sub(/old/, "..."`, and the new rule looked only right behind the bracket.
- Condition 3: with one of the three seeds v refused one line of this repo that r allows. It is a line of `dev/test_si.py` with a made-up key inside a call, which is meant to be refused.
- No harmless command was refused, and the time held.

Experiment 238 is the second attempt.
