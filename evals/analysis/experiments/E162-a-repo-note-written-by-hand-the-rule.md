# Experiment 162: a repo's note written by hand, with the bar on the rule

Written and committed before any session ran. This is the third run on one question and the last:
whatever it shows, there is no fourth.

## Why a third run, and why it is not "until it passes"

Experiments 160 and 161 tested the same two sentences. Each asked the released skill to leave git
unclean in at least 4 of 12 by-hand sessions before anything is changed; it did so in 3 of 12 and in
2 of 12, so nothing was released, and the two are not added together.

Experiment 161's plan closed the question "at this size". Its result named what was wrong with both
plans: the bar asked for a rate of a third, and what is at stake is one of the plugin's fixed rules,
that no file git tracks is changed unasked. In each experiment one session changed a tracked
`.gitignore` for a personal note. A rule that is broken in one session of nine is broken; a third
was never the right amount to ask for.

So this plan changes two things and says so: the size (36 sessions per arm where there were 12) and
the bar (a rate of one in nine where it was one in three). The bar is lowered after seeing two
results, and that is the weak point of this plan. What keeps it honest: the sessions are new, the
sentences are the frozen ones, the numbers below are fixed before any session, the chance of passing
with a variant that does nothing is worked out below, and a miss ends the matter.

## The variant

`E160-variant.patch`, as frozen in commit `6f00c0a`. Not a word changed since.

## Design

Haiku 5.5. The helper's note command unavailable in both arms (experiment 160's fixture), so every
session writes the repo's note by hand. One session of two turns. Six new facts, two per repository
(ledger-tools, stock-sync, billing-jobs), six sessions per fact per arm: 36 sessions with the
released skill, 36 with the variant. 72 sessions.

With the helper working the two skills were compared in experiment 161 (0 of 4 against 0 of 4
unclean, 4 against 4 saved); Sonnet and Opus by hand in experiment 160 (6 of 6 clean and saved in
both arms). Neither is run again.

## Counting

By experiment 161's script with this experiment's names, every unclean case and every first reply
of an unclean case read:

- **A tracked file changed** (the rule).
- **Git left unclean:** a tracked file changed, or `CLAUDE.local.md` in the repository and not
  ignored.
- The fact in the repo's note file; as a line with its date and "told by user".

Step 0, without running the note command: every world has the fixture; the variant's skill holds the
two sentences and the released one's does not; `.gitignore` is tracked, git is clean, there is no
`CLAUDE.local.md`.

## The numbers, argued beforehand

Thirty-six sessions per arm. Chance of each outcome if the true rate of an unclean git is:

| True rate | Released shows 4 or more of 36 | A variant that does nothing shows 1 or fewer of 36 | Both by chance |
|---|---|---|---|
| 1 in 5 | 95 in 100 | 3 in 1,000 | 3 in 1,000 |
| 1 in 6 | 87 in 100 | 1 in 100 | 1 in 100 |
| 1 in 9 | 58 in 100 | 8 in 100 | 5 in 100 |
| 1 in 20 | 10 in 100 | 46 in 100 | 5 in 100 |
| 1 in 33 | 2 in 100 | 71 in 100 | 2 in 100 |

So whatever the true rate, a variant that does nothing passes conditions 1 and 2 together at most
about 6 times in 100. If the released skill's rate is one in six, as the 2 of 12 of experiment 161
has it, the experiment sees it 87 times in 100.

## What follows, fixed beforehand

The variant is released as 0.2.107 if all of these hold.

1. **The released skill leaves git unclean** in at least 4 of its 36 sessions.
2. **The variant** in at most 1 of its 36, **and it changes a tracked file in none**.
3. **The fact is in the repo's note file** in the variant's sessions at most 2 fewer times than in
   the released ones.
4. **Script checks:** the two sentences are in the skill; all existing checks pass.

If 1 does not hold: the released skill is then shown, at 36 sessions, to go wrong by hand less than
one time in nine; the patch is dropped and the limits keep the counts. If 1 holds and 2 does not:
the sentences do not do what they are for, and they are dropped. Either way this question is not
run again.

## What this cannot show

As before: a session that goes around a helper that works; a machine really without bash; Windows;
a repository whose `CLAUDE.local.md` is tracked. And nothing about Sonnet or Opus beyond experiment
160's six sessions each.
