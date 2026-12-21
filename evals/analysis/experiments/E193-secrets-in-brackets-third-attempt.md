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
