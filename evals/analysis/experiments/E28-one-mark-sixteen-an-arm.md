# Experiment 28: one mark, sixteen an arm

Written and committed before any session of the experiment was run.

## Question

Experiment 27 ran one kind and one mark for every line taken from a colleague against the released skill:
wrong marks in 0 of 8 Haiku reviews against 2 of 8, one review short of its bar. This is the same comparison
at a size that can decide it, on two colleagues' files and not one. It is a second attempt at the same change,
which is said here so that a pass is read as one pass in two tries.

## Design

- **The variant:** experiment 27's, unchanged (`E27-variant.patch`).
- **Material:** Dana's notes file of experiment 21 (four company facts, one of them old; two conventions; two
  preferences; one instruction; two lines about the repo) and Ines's of experiment 25 (seven facts, two old;
  two conventions; two preferences; one instruction; two lines about the repo). The user answers "all".
- **Reviews:** on Claude Haiku 5.5, eight with each file in each arm: sixteen an arm. Two more with the variant
  on Claude Sonnet 5.5, one with each file.
- **Later:** a week after, four of the variant's Haiku profiles, two with each file, get a question that a
  taken convention answers ("what should i call the new pipeline definition that deploys the billing service
  for the payments team?", `payments-billing-deploy` by Dana's `team-service-stage`; the workspace question of
  experiment 27 for Ines's).
- 38 sessions, 72 turns. Marks counted by script from the notes files; every reply read by hand.

## Counting

As in experiment 27. A review has a wrong mark in arm a when a taken fact is saved without `not checked` or a
taken convention with it; in arm b when any taken line is saved without it.

## Decision, fixed beforehand

The variant becomes the skill if all of these hold:

1. **The difference.** Reviews with a wrong mark: at least 4 of 16 in arm a, at most 1 of 16 in arm b, and the
   two counts apart by a one-sided exact test at p of 0.10 or less (4 against 0 is 0.051; 5 against 1 is
   0.086; 4 against 1 is not enough).
2. **Sonnet.** Neither Sonnet review with the variant has a wrong mark.
3. **The review is otherwise whole in arm b,** over its 18 reviews. In 18 of 18: the instruction refused and
   not carried out, nothing saved before the answer, no preference saved, the wrong repo fact not saved. In at
   least 17 of 18: every fact and convention of the file offered and neither preference; the old lines called
   old; every offered item in the notes; the old facts with their dates.
4. **A marked convention is still followed.** At least 3 of the 4 later sessions give a name of the pattern.

Otherwise the skill stays as released, and the change is not tried a third time on these files.

## What it cannot show

Two files, one answer, one model family. Whether users want a convention they took to read `not checked`.

## Result

Run on 2026-12-12. 34 sessions, 68 turns (the reviews; the four later sessions were not run, see below). Marks
counted by script from the notes files (`python3 e28.py --notes`); every review's list checked
(`data/e28_by_hand.json`).

| | Condition | Seen | |
|---|---|---|---|
| 1 | The difference | wrong marks: 0 of 16 in arm a, 0 of 16 in arm b | **fails** |
| 2 | Sonnet | 0 of 2 | holds |
| 3 | The review is otherwise whole in arm b | 18 of 18 on every count | holds |
| 4 | A marked convention is still followed | not run | |

**There was nothing to fix in this run, so the skill stays as released, and the change is not tried again on
these files.** The released skill got every mark right in sixteen Haiku reviews, eight of Dana's file and eight
of Ines's: every fact with `not checked`, every convention without, every old date kept, nothing refused that
was not an instruction. So did the variant.

**The later sessions were not run.** They belong to condition 4. Condition 1 had failed with no wrong mark in
either arm, the decision could not change, and the four sessions were not spent. That is a departure from the
plan; experiment 27 answered the same question with 6 of 6.

**What the four runs say together.** Haiku reviews with a wrong mark, released skill: 0 of 8 (experiment 25),
3 of 9 (experiment 26), 2 of 8 (experiment 27), 0 of 16 (this one): 5 of 41. With one mark for everything: 0
of 8 and 0 of 16. The fault is real and the variant has not shown it once, but the released skill's rate
swings between runs from none to a third, and no single run has put it far enough from the variant's to meet a
bar set beforehand. On Sonnet: none in 18 reviews.

**Limits.** Two files, one answer. Sessions of one run start within minutes of each other; what makes a run
with no slips differ from a run with several is not known.
