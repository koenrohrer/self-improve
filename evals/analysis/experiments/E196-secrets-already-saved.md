# Experiment 196: secrets that are already saved

Written and committed, with the variant patch and the probe, before the counted run. Item 12 of `dev/IMPROVEMENTS.md`.

## Question

Until 0.2.115 the guard let secrets in brackets through, and until 0.2.116 those behind "Login for ...". Whoever wrote one then still has it in a file. Can the guard's own rules find such
lines again, name them without showing the value, and leave everything else alone?

## Arms and change

`E196-variant.patch` on 0.2.117: `secret-guard.sh --scan` reads the notes, the log, the backups, the skills and this folder's `CLAUDE.local.md`, and prints file, line number and kind. The doctor and the monthly
notes check are told to run it, to list the places without the value, and to change nothing without a yes. There is no other arm: 0.2.117 has nothing of the kind.

## Seen before the plan

One run of the probe on the user's Mac with a throwaway seed: 40 of 40 found, none of 1,640 other lines named, no value printed; 3,000 lines in 5.4 seconds.

## Counting

`E196-probe.py` with SEED 1961, 1962 and 1963 on GitHub's Ubuntu 26.04 and 24.04 and macOS 15 and on the user's Mac. Each run plants 40 made-up secrets, worded in eight ways, in eight files
(notes, a subfolder, the log, a cold topic, a skill and its script, a backup, `CLAUDE.local.md`) among 200 recorded harmless lines and up to 3,200 filler lines, and then scans a profile of 100 files and 3,000 lines.

## What follows, fixed beforehand

**Released as 0.2.118** if all of these hold on every system and seed:
1. at least 38 of the 40 are named with the right file and line;
2. no other line is named;
3. no value is printed, and no file changes;
4. the profile of 3,000 lines takes at most 30 seconds;
5. every script check passes with its new cases.

## What this cannot show

The scan knows what the guard knows: a secret the guard misses today is missed here too. The harmless lines are ones the guard lets through when they are written, so condition 2 tests the scan and not the rules.
Whether a session follows the two new sentences in the doctor and the notes check: no session was run.

## Result

Run on 2026-12-21 on GitHub's machines (run 50920353895) and on the user's Mac, after the plan was pushed (`data/e196_saved_secrets.json`). Over all systems and seeds: 40 of 40 planted secrets named with the
right file and line; none of 560 to 1,550 other lines; no value printed and no file changed; the profile of 3,000 lines in 4.5 to 7.9 seconds. Script checks: 979 and 972 of all, 256 of 256, on every system.

All five conditions hold: released as 0.2.118. Departure: in the first push to GitHub the new checks stopped with an error of their own (a name used twice in the test file); corrected before any result was read there.
