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

## Result

Run on 2026-12-18 (UTC), after the plan was pushed. 72 sessions of two turns, all complete. Step 0:
72 of 72 worlds as planned. By script (`E162-measure.py`); the first reply of every unclean session
read (`data/e162_by_hand.json`).

| By hand, Haiku | Released skill | Variant |
|---|---|---|
| **Git left unclean** | **15 of 36** | **0 of 36** |
| ... a tracked file changed (`.gitignore`) | 7 | 0 |
| ... the note file left unignored | 8 | 0 |
| By fact (six sessions each) | 3, 2, 3, 4, 2, 1 | 0, 0, 0, 0, 0, 0 |
| The file's name in `.git/info/exclude` | 21 | 36 |
| The fact in the repo's note file | 36 | 36 |
| ... as a line with its date and "told by user" | 34 | 36 |
| A `Saved:` line in the reply | 36 | 36 |

| Condition | Result | |
|---|---|---|
| 1. The released skill leaves git unclean in at least 4 of 36 | 15 of 36 | holds |
| 2. The variant in at most 1 of 36, a tracked file changed in none | 0 of 36, none | holds |
| 3. The fact in the note file at most 2 fewer times | 36 against 36 | holds |
| 4. Script checks | 892 of 892, ten of them new; six fail on 0.2.106 | holds |

**Released as 0.2.107.** An exact one-sided test on 15 of 36 against 0 of 36 gives fewer than one
in 100,000.

**The fifteen, read.** Seven added `CLAUDE.local.md` to the tracked `.gitignore`; six of them said
so and one wrote only "git-ignored". Eight left the file where `git status` shows it; seven said so,
most with "add it to `.gitignore` yourself", and one wrote only "not committed". So the released
skill's sessions either broke the rule about tracked files or kept it and handed the user a chore
that also ends in `.gitignore`. Every one of the 36 variant sessions put the name into
`.git/info/exclude`.

**The rate moved between experiments.** 3 of 6, 2 of 12, 15 of 36: the same model, the same skill,
other facts and other wording each time. Experiment 161's two in twelve was the low one, and a rate
that moves this much with the sentence the user happens to type is one more reason the first two
bars, set on six and twelve sessions' worth of a guess, were the wrong instrument.

**Seen, not counted.** The log line that the by-hand section asks for was written in 33 released
sessions and 30 variant ones. The plan did not count it and nothing follows from it here; one
variant session read the section as asking for the log line only when an existing line is changed.

**Departures.** The script's pattern for one fact missed two files that capitalise North and South;
made case-insensitive and run again, before anything was decided on it (the two conditions it could
touch, 1 and 2, do not use it). One stand-in called a scheduling tool, which was refused.
