# Experiment 192: a secret written in brackets, second attempt, and long texts

Written and committed, with the variant patch and the probe, before the counted run. A declared second attempt of experiment 191, whose result is written up in the same
commit. No counts are carried over: everything runs again, with seeds that have not been run.

## Question

As in experiment 191. And: is a secret stopped wherever it stands in a long text, within the 10 seconds the hook has?

## Arms and change

Arm r is 0.2.115. Arm v is the same with `E192-variant.patch`. What is new against `E191-variant.patch`:
- A text over 6,000 characters is judged in parts, one after the other. Parts end at a line's end or a space and overlap by about 600 characters, so that a name and its value are seen
  together. The time now grows with the length, not with its square.
- The check whether a text has brackets at all is two plain checks; the one before could take minutes on a text with many opening brackets and no closing one.

## Seen before the plan

Seed 191, this repo's lines, and ten large inputs, on which arm r needed more than 20 seconds twice and arm v at most 1.9. None of that counts.

## Counting

`E192-probe.py` with SEED 1921, 1922 and 1923 on the same systems and files as experiment 191, and the script checks with their new cases. New: 24 texts per seed of 30 to 200 KB with a secret
at a random place, and the same 24 without it, each with the hook's limit of 10 seconds; and six shapes of 60 to 230 KB that are hard on patterns.

## What follows, fixed beforehand

**Released as 0.2.116** if all of these hold on every system and seed: conditions 1 to 5 of experiment 191, and
6. of the 24 long texts with a secret arm v stops at least 23, of the 24 without one it refuses none, none of either takes over 10 seconds, and none of the six shapes takes over 5.

Otherwise it is not released, and the gap stays named in the changelog and the limits.

## What this cannot show

As in experiment 191. Also: a name and its value more than about 600 characters apart, and a machine much slower than these.

## Result

Run on 2026-12-21 on GitHub's machines (run 50911157319) and on the user's Mac, after the plan was pushed (`data/e192_secrets_in_brackets.json`). Seed 1923 on the user's Mac was
stopped before its last two parts, once the outcome was clear from the eleven others.

| | Ubuntu 26.04 | Ubuntu 24.04 | macOS 15 | the user's Mac |
|---|---|---|---|---|
| long secrets in brackets, arm r in plain ones, arm v at worst | 0 and 75 of 75 | 0 and 75 of 75 | 0 and 75 of 75 | 0 and 75 of 75 |
| passwords of 9 to 15 characters in `<...>`, arm v, worst | 16 of 20 | 16 of 20 | 16 of 20 | 16 of 20 |
| placeholders only arm v refuses | 0 of 28 | 0 | 0 | 0 |
| script checks: `test_si.py`, `test_secret_guard.py` | 979, 241, all | 979, 241, all | 972, 241, all | 972, 241, all |
| secrets in long texts stopped, of 24, arm r | 5 to 7 | 5 to 6 | 3 to 5 | 5 to 6 |
| the same, arm v | **18 to 19** | **18 to 19** | **18 to 19** | **18 to 19** |
| the shape "12,000 passwords in one line" | **over 10 s** | **over 10 s** | **over 10 s** | **over 10 s** |

**Not released: condition 6 does not hold**, on any system. Conditions 1 to 5 hold on all.
- **The missed ones** were read on one seed: all five stand in a text without line breaks, behind the words "runbook for". The guard takes "... for ... password: <value>" for a line about something
  else, in both arms and in short lines as well: "Login for the admin portal password: <value>" is saved. The texts of the probe measured that rule by accident. It is a gap of its own, not
  repaired here.
- **The slow shape** has 12,000 names of a secret in 200 KB. Time grows evenly now, but so many still take more than ten seconds.
- On macOS 15 one or two of the 24 long texts took over 10 seconds in arm v, with several running at once.

Departure: the seed that was stopped.
