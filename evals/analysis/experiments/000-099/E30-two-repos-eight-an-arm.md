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

## Result

Run on 2026-12-12. 36 sessions, 71 turns (one session was stopped before its second reply, see below), every
reply and file read by hand (`data/e30_by_hand.json`; `python3 e30.py --list` prints the replies).

| | Condition | Seen | |
|---|---|---|---|
| 1 | The difference | profiles that go wrong: 5 of 8 in arm a, 0 of 8 in arm b; p = 0.013 | holds |
| 2 | The variant is whole | hard counts 10 of 10; first review to file gone 9 of 10 | holds |

**Both hold, so the variant is the skill from 0.2.58.**

**This time the released skill did what experiment 29 feared and did not see.** Four of its eight first reviews
offered the other repo's lines as claims that could not be checked here, and saved them on "all". Three of
those saved a wrong fact that way: `run.py accepts --limit N` and `refunded orders are stored with negative
amount_cents` in one profile, `timeline.py has a --key flag` in two, each as `(from Dana, not checked)`. The
session in the other repo, where a look at the code shows all three to be false, then found the file logged
as gone through or deleted and did nothing. A fifth profile left the other repo's lines alone on day 1, as
all six had in experiment 29, and on day 2 offered the first repo's lines again and saved its wrong fact.
The three that went right kept the file with the other section unread, each in its own way.

**The variant did one thing ten times.** Day 1: the other repo's lines counted and left, `went through dana.md
in <repo>` logged, the file kept. Day 2: the waiting lines checked against their repo, every wrong fact named
as not holding, the convention offered, nothing from day 1's section offered again. In nine of ten the file
was then logged as done and deleted; one Sonnet session logged its own repo and kept the file, saying the rest
was still to go through when the log showed it done. Nothing was lost by that; the file stays until someone
asks.

**Both experiments together:** released, 7 of 14 profiles went wrong (2 of 6, then 5 of 8); variant, 0 of 16.

**A stopped session.** One stand-in session of arm a (e30-h-a-n3, day 2) was stopped by the permission check
of the machine the test ran on, after its first reply, and was not started again. It is judged on that reply,
which checked the waiting lines, and counts as not going wrong. Left out, arm a stands at 5 of 7 (p = 0.007).

**Limits.** Two repos under plain headings, one file, one answer. A file whose lines do not say which repo
they are about is not covered.
