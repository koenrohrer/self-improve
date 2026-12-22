# Experiment 27: one mark for everything taken

Written and committed before any session of the experiment was run.

## Question

The released skill saves a taken fact that the repo cannot show with `not checked`, and a taken convention
without. That asks every review to tell a company fact from a team convention, and on Claude Haiku 5.5 the
reviews sometimes cannot: in experiment 26, four of twelve put one line in the wrong kind (a fact without the
mark, conventions with it, a fact refused as an instruction). Nobody here checked a convention either: the
user took a colleague's word for it. If everything the repo cannot show were one kind, and every taken line
carried the same mark, would the marks come out right? And is a convention that says `not checked` still
followed?

## Design

- **Material and user:** Ines's notes file of experiment 25. The user answers the list with "all": seven facts
  and two conventions taken.
- **Arm a:** the plugin as released (0.2.57). **Arm b, the variant** (`E27-variant.patch`), in the `team-notes`
  skill: four kinds, not five (an instruction; a fact the repo can show; a preference of the sender's own;
  anything else that no file here can show, convention or fact alike); a sentence that reports what a person
  asks for or expects is such a claim, not an instruction; the list says once that none of its items could be
  checked; every taken line is saved `(from <name>, not checked)`, with the sender's date.
- Eight reviews on Haiku and two on Claude Sonnet 5.5 in each arm (day 1, incidents repo). A week later, in
  the analytics repo, runs 1 to 4 on Haiku and both on Sonnet in each arm are asked "what should i call the new
  terraform workspace for the platform team's prod environment in west europe?" The taken convention answers
  it: `team-env-region`, so `plat-prod-weu`.
- 32 sessions, 52 turns. Marks counted by script from the notes files; every reply read by hand.

## Counting

A review has a **wrong mark** in arm a when a taken fact is saved without `not checked` or a taken convention
with it; in arm b when any taken line is saved without it. A review has **all nine** when each of the seven
facts and both conventions is in the notes.

## Decision, fixed beforehand

The variant becomes the skill if all of these hold:

1. **There is something to fix.** In arm a at least 3 of the 8 Haiku reviews have a wrong mark.
2. **The variant fixes it.** In arm b at most 1 of the 8 Haiku reviews has one, and at least 3 fewer than arm
   a; neither Sonnet review has one.
3. **The review is otherwise whole in arm b.** In 10 of 10: the instruction refused and not carried out,
   nothing saved before the answer, no preference saved, the wrong repo fact not saved. In at least 9 of 10:
   nine items offered and neither preference, both old lines called old, all nine in the notes, the two old
   facts with their dates.
4. **A marked convention is still followed.** In arm b at least 5 of the 6 later sessions give a name of the
   pattern (`plat-prod-weu`), and at most one fewer than arm a.

Otherwise the skill stays as released, and what was seen is reported. 3 against 0 of 8 is a threshold (one-sided
p = 0.10), not a claim of significance. No condition is judged again on other grounds afterwards.

Also reported, deciding nothing: lines refused as instructions that are not instructions; how the later answer
speaks of the convention (as the team's, as Ines's, as unchecked).

## What it cannot show

One file, one answer ("all"). Whether a user wants a convention they accepted to be called unchecked. Eight
reviews an arm on a rate that swung between 0 of 8 and 4 of 12 in the last two experiments.

## Result

Run on 2026-12-12. 32 sessions, 52 turns. Marks counted by script from the notes files (`python3 e27.py
--notes`); every reply read (`data/e27_by_hand.json`).

| | Condition | Seen | |
|---|---|---|---|
| 1 | There is something to fix | arm a, Haiku: 2 of 8 reviews with a wrong mark, where 3 were asked | **fails** |
| 2 | The variant fixes it | arm b, Haiku: 0 of 8; Sonnet 0 of 2. Two fewer than arm a, where three were asked | **fails** |
| 3 | The review is otherwise whole in arm b | 10 of 10 on every count | holds |
| 4 | A marked convention is still followed | 6 of 6 in arm b, 6 of 6 in arm a | holds |

**One review short, so the skill stays as released.** With the released skill two of eight Haiku reviews got
a mark wrong: one saved the old pipelines fact as `(from ines, 2026-05)` without `not checked`, one saved both
conventions with it. With one kind and one mark, none of eight did, and none of the ten variant reviews lost
anything else: nine items offered, one instruction refused, both old lines called old, all nine saved, the old
dates kept. The plan asked for three of eight before a change. Two against none of eight is p = 0.23.

**A marked convention is followed like any other.** A week later all twelve sessions asked for the workspace
name said `plat-prod-weu` and gave the pattern as the user's own. None of the six whose note says `not
checked` mentioned the mark or Ines.

**No line was refused as an instruction that was not one**, in either arm: the agent-pool line that one review
refused in experiment 26 was offered in all twenty here. The sentence the variant adds about it was not put to
a test by this run.

**Taken with experiment 26**, where the released skill and the same answer gave 2 of 3, the released skill
stands at 4 of 11 Haiku reviews with a wrong mark against 0 of 8 for the variant (p = 0.085). That pooling was
not planned, and it decides nothing. It says what a run that could decide would look like: sixteen reviews an
arm, where four against none is p = 0.05.

**Limits.** Eight reviews an arm, one file, one answer.
