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
