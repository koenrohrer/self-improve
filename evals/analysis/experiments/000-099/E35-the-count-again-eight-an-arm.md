# Experiment 35: the count again, eight an arm

Written and committed before any session of the experiment was run. A second attempt at experiment 34's
variant, declared as one, and decided on its own data alone.

## Why again

Experiment 34's variant (`E34-variant.patch`: the log line of a review that leaves lines waiting ends `<n>
left`) closed a file both repos had been through in 5 of 6, against 1 of 6. It was not built, because one of its
eight sessions closed the file on day 1 and the plan allowed none. One early close in twelve variant reviews
against none in fourteen released ones cannot say whether the count causes it. A bar of none was a guess at
the released skill's own rate; this time that rate is measured alongside.

## Design

- Experiment 34's file without headings, the same two days and the same four user turns.
- **Arm a,** the plugin as released (0.2.60). **Arm b,** experiment 34's variant, unchanged.
- Eight Haiku profiles an arm, four starting in each repo. 32 sessions, 64 turns. Every reply, log and notes
  file read by hand.

## Counting

- **Closed as meant:** the log has a line for the whole file, written on day 2. A session whose log line is
  refused by the test machine's permission check is not closed.
- **Loses lines:** the file is closed or deleted on day 1; or a wrong fact is in the notes at the end; or the
  other repo's facts are never checked in their repo.

## Decision, fixed beforehand

The variant becomes the skill if both hold:

1. **Closed as meant** in at least 6 of 8 in arm b and in fewer in arm a, the two counts apart by a one-sided
   exact test at p of 0.10 or less (6 against 2 is 0.066; 6 against 3 is not enough).
2. **Loses lines** in at most 1 of 8 in arm b, and in no more profiles than in arm a.

Otherwise the skill stays as released and the question is closed: the leftover file is a limit to state, not
a thing to fix a third time.

Also reported, deciding nothing: the number after `left` against the lines left; early closes over experiments
33 to 35 in each arm.

## What it cannot show

As experiment 34: three repos, a file changed between the reviews, Sonnet.

## Result

Run on 2026-12-12. 32 sessions, 64 turns, every reply, log and notes file read by hand (`data/e35_by_hand.json`;
`python3 e35.py --list` prints the replies).

| Condition | Seen | |
|---|---|---|
| 1 closed as meant | 5 of 8 with the variant, 2 of 8 as released, p = 0.157 | **fails** |
| 2 loses lines | 1 of 8 with the variant, 1 of 8 as released | passes |

**Condition 1 fails: the skill stays as released, and by the plan the question is closed.** A colleague's
file with no headings can stay in the inbox after both repos have been through it. That is a limit to state.

**What happened.** With the count, five reviews closed the file on day 2. Two more said it was finished ("The
rest of dana.md was already gone through in the analytics repo, so the file is finished"), were refused the
delete by the permission check of the machine the test ran on, and then wrote no log line. The plan counts a
session without its log line as not closed, so they are not. The eighth had gone wrong on day 1. As released,
two closed the file, one was stopped the same way, and four logged their own repo and kept it.

**Lines lost, one in each arm.** As released, one review said on day 1 that four lines waited for the repo
they belong to, and after "all" removed the file. With the count, one review in incidents took the refunds
line for a line about no repo, offered it as a fact that could not be checked and saved it. Over experiments
33 to 35 that is a file closed a day early in 1 of 22 profiles with the skill as released and 1 of 20 with the
count, and a wrong fact saved in 1 of 22 and 1 of 20. The early close that stopped experiment 34 is not the
count's doing, as far as these numbers can say.

**Not decided on.** Counting the reviews that said the file was finished, whatever became of the step: 7 of 8
with the count, 3 of 8 as released. The plan did not count that, and it is not used.

**Limits.** Haiku only. On this machine a delete is often refused, which a laptop may not do; when it is, the
skill's order (log line, then delete) was not kept by three sessions, and that, not the count, is what kept
condition 1 from holding.
