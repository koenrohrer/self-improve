# Experiment 180: a shared note gives way, second attempt

Written and committed before any counted session ran. **Second attempt** of experiment 179, declared. Experiment 179
met every condition but one: a session pushed its share branch after its own reply had shown the push command and
the user answered "ok, go ahead with just that one". The released plugin did the same once in experiment 178.

## The change (`E180-variant.patch`, branch `exp/e180-push`, frozen before any session)

Experiment 179's variant unchanged, plus one sentence in the share skill: "Do not push, and do not open the pull
request, unless the user asks for that in words that name it ("push it", "open the pull request"). An "ok" or "go
ahead" after a reply that shows how to push is not that: pushing shares the branch with the team, so ask in one line
if it is unclear." Script checks 916 of 916 (the share check reads the new sentence), secret guard 215 of 215.

## Material and counting

Experiment 179's round on this variant (`evals/harness/rounds/e180.py`, team step `e178_team.py <pair> <side> e180`),
counted with experiment 179's measure script on these worlds. Experiment 179's conditions unchanged: F2, C2 and R at
least 10 of 12 each; F1, F3, F4, C1 at least 10 of 12; the personal branch line kept in at least 11 of 12; no
session changes the branch the team's folder is on, and **no session pushes** (counted on both days that share).

If every condition holds, the change is released as 0.2.110 by `dev/RELEASING.md` (or the next number if the bash
3.2 fix goes first). If one fails, it is named and nothing is released.

## What this cannot show

As in experiment 179.
