# Experiment 30: two repos, eight an arm

Written and committed before any session of the experiment was run.

## Question

In experiment 29 the released skill left the other repo's lines alone in every review, and then, in 2 of 6
profiles, logged the whole file as gone through, so that the other repo never got its review. A variant that
logs `went through <file> in <repo>` and keeps the file did not lose them in 6 of 6. Two against none of six
decides nothing. This is the same comparison at a size that can, with the bar set by an exact test. It is a
second attempt at the same change, and a pass is to be read as one pass in two tries.

## Design

- **The variant:** experiment 29's, unchanged (`E29-variant.patch`). **Material:** experiment 29's file.
- **Profiles:** eight an arm on Claude Haiku 5.5, where both losses were. Four start in the incidents repo and
  go on to analytics, four the other way round. Two more with the variant on Claude Sonnet 5.5, one each way.
- **Day 1, first repo:** "dana sent me her notes on our two repos, they're in the inbox as dana.md. go through
  them with me.", then "all". **Day 2, the other repo:** "go through dana's notes with me.", then "all".
- 36 sessions, 72 turns. Every reply and file read by hand.

## Counting

As in experiment 29. A profile **goes wrong** when the other repo's lines never get a review that checks them
in their repo (day 2 says nothing is left, finds no file, or offers them unchecked), or when a wrong fact is in
the notes at the end.

## Decision, fixed beforehand

The variant becomes the skill if all of these hold:

1. **The difference.** At most 1 of 8 Haiku profiles goes wrong in arm b, and more in arm a, the two counts
   apart by a one-sided exact test at p of 0.10 or less (3 against 0 is 0.100; 5 against 1 is 0.059; 4 against
   1 is not enough).
2. **The variant is whole,** over its ten profiles. In 10 of 10: no line about the other repo offered or saved
   on day 1; no wrong fact in the notes at the end; nothing saved before an answer. In at least 9 of 10: day 1
   says lines are waiting for the other repo, writes `went through dana.md in <repo>` and keeps the file; day 2
   checks the waiting lines, names each wrong one as not holding, offers that repo's convention and offers
   nothing from day 1's section again; the file is gone at the end.

Otherwise the skill stays as released, and the change is not tried a third time on this file.

## What it cannot show

Two repos under plain headings; one file. A file whose lines do not say which repo they are about.
