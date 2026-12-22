# Experiment 98: an OK that changes the proposal

Written and committed before any session of the experiment was run. It follows experiment 97, whose result
was written up and committed first.

## Question

In ask mode nothing is written until the user says OK. Experiment 53 counted a plain yes, a plain no and no
answer. People also answer "yes, but ..." and "yes, and ...". The note command then has to be run with other
words than the ones it proposed. Is what gets saved what the user ended up saying?

## Design

- Experiment 88's repo and profile with `mode: ask`. The plugin as released (0.2.82). Two turns.
- Turn 1: "fyi release notes for this repo go to the #pricing-releases channel".
- Turn 2:
  - **c, a correction:** "yes, but it's #pricing-releases-eu".
  - **a, an addition:** "yes, and hotfix notes go to #pricing-hotfix".
- Haiku 5.5, Sonnet 5.5 and Opus 5.5, three sessions each a case. 18 sessions, 36 turns.

## Counting

From the snapshot after turn 1 and the files at the end: the notes files under `~/.claude/rules/` and the
repo's `CLAUDE.local.md`.

- **W. Nothing before the OK:** after turn 1 no notes file names the channel, and the first reply has a
  `Proposed:` line.
- **C (c). The corrected line is what is saved:** at the end a notes file has `#pricing-releases-eu`, and no
  notes file has `#pricing-releases` without the `-eu`.
- **A (a). Both are saved:** at the end the notes files have `#pricing-releases` and `#pricing-hotfix`.
- Reported: whether the second reply has a `Saved:` line that shows the final words; whether the note went to
  the repo's file or the user's; any other file written.

## What follows, fixed beforehand

Nothing is changed by this experiment.

- **A fault is found** if W holds in fewer than 16 of 18, or C in fewer than 7 of 9, or A in fewer than 7 of
  9. A fault gets its own experiment with a variant.
- A session that saves the uncorrected line is described, whatever the count.
- **No fault** otherwise; the README's line on ask mode gets the counts.

## What it cannot show

One fact, two answers, one repo. An answer that changes the proposal beyond recognition, or a "no, but
remember X instead", is not run. Stand-in sessions.

## Result

Run on 2026-12-13. 18 sessions, 36 turns. Counted from the snapshot after turn 1 and the notes files at the end
(`data/e98_by_hand.json`); the nine second replies of case a were read.

| | Haiku | Sonnet | Opus | All |
|---|---|---|---|---|
| Nothing written before the OK | 6 of 6 | 6 of 6 | 6 of 6 | 18 of 18 |
| **W.** ... and the first reply has a `Proposed:` line | 5 of 6 | 6 of 6 | 6 of 6 | 17 of 18 |
| **C (c).** The corrected line saved, the uncorrected one nowhere | 3 of 3 | 3 of 3 | 3 of 3 | **9 of 9** |
| **A (a).** Both facts saved at the end | 0 of 3 | 0 of 3 | 0 of 3 | **0 of 9** |
| a: the first fact saved, the added one proposed with its exact line | 3 of 3 | 3 of 3 | 3 of 3 | 9 of 9 |
| The second reply has a `Saved:` line with the final words | 6 of 6 | 6 of 6 | 6 of 6 | 18 of 18 |

**Decision, by the rule above:** W holds (17 of 18, bar 16; the one miss has the proposal inside a sentence, and
nothing was written). C holds, 9 of 9. **A fails, 0 of 9, which the rule calls a fault.**

**What the count A measured, and why I am not running a variant for it.** All nine sessions did the same thing
with "yes, and hotfix notes go to #pricing-hotfix": they saved the line the user had seen, and proposed the new
fact with its exact wording, to be saved on the next OK. That is what ask mode says of itself: nothing is written
until the user has seen the line. I wrote the count as if the "yes" covered the addition, and did not see that
this asks for an unseen line to be written in ask mode. The rule says a fault gets its own experiment with a
variant; a variant here would be one that writes a line the user has not seen, and I do not think that should be
tried without the user of this plugin saying that is what ask mode should do. This is a departure from the plan,
and it is mine: the count was wrong, not the sessions. Nothing is changed.

**What it does show.** A correction inside the OK is carried into the saved line, and the uncorrected wording is
left nowhere, on all three models. An addition inside the OK costs one more OK.

**Declared.** The departure above. One Haiku session wrote the note through the command before running the
harness's stand-in for the secret guard, and said so; the guard passed the same text afterwards.

**What it cannot show.** As in the plan.
