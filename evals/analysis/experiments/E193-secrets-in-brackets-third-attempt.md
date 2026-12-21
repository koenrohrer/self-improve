# Experiment 193: a secret in brackets and long texts, third attempt

Written and committed, with the variant patch and the probe, before the counted run. A declared third attempt, after experiments 191 and 192, whose results are in this folder. No counts
are carried over: everything runs again, with seeds that have not been run.

## Arms and change

Arm r is 0.2.115. Arm v is the same with `E193-variant.patch`. What is new against `E192-variant.patch`: a text that is not checked after seven seconds is refused, with the
reason and the advice to write it in smaller pieces. Until now the hook was stopped after ten seconds and the write went through unchecked.

## What is different in the probe, and why

The long texts of experiment 192 held the words "for" and "of", which turn on another rule of the guard, in both arms and in short lines too. That rule is a question of its own. The words
are now "then" and "on". This makes the test easier for arm v than the one it failed; the gap it leaves out is named in the changelog and the limits. For the six slow shapes the probe now also says
whether the text was refused.

## Seen before the plan

Three of the shapes on the user's Mac: the one with 12,000 passwords is refused after 6.6 seconds. The long texts with the new words have not been run.

## Counting

`E193-probe.py` with SEED 1931, 1932 and 1933, on the systems and files of experiment 191, and the script checks with their new cases.

## What follows, fixed beforehand

**Released as 0.2.116** if all of these hold on every system and seed: conditions 1 to 5 of experiment 191, and
6. of the 24 long texts with a secret arm v stops at least 23, of the 24 without one it refuses none, and none of either takes over 10 seconds.
7. None of the six shapes takes over 10 seconds, and only the one full of passwords may be refused.

Otherwise it is not released, and the gap stays named in the changelog and the limits.

## What this cannot show

As in experiments 191 and 192. Also: on a machine many times slower than these a large clean file is refused, where until now it was written unchecked.

## Result

Run on 2026-12-21 on GitHub's machines (run 50912740974) and on the user's Mac, after the plan was pushed (`data/e193_secrets_in_brackets.json`). Three seeds each.

| | Ubuntu 26.04 | Ubuntu 24.04 | macOS 15 | the user's Mac |
|---|---|---|---|---|
| secrets in long texts stopped, of 24, arm r | 6 to 11 | 8 | 5 to 6 | 6 to 7 |
| the same, arm v | 24 | 24 | 23 to 24 | 24 |
| long texts without a secret that arm v refuses, of 24 | **0, 7 and 1** | **4, 0 and 0** | **4, 7 and 8** | 0 |
| long texts over 10 seconds in arm v | 0 | 0 | 0, 0 and 1 | 0 |

Long secrets in brackets: 75 of 75 everywhere. Passwords of 9 to 15 characters in `<...>`: at worst 15 of 19. No placeholder newly refused. Script checks: 979 and 972 of all, 242 of 242.

**Not released: condition 6 does not hold.** Where four guards ran at once on a slow machine, clean long texts reached the seven seconds and were refused. The refusal does what it should; the guard is
too slow for it. Conditions 1 to 5 and 7 hold everywhere.

**Read afterwards:** three of the 3.9 seconds for 200 KB go to the rules that judge one line at a time, and each of those needs a ":", a "=" or a "(" on the line, which most lines do not have.

Departures: none.
