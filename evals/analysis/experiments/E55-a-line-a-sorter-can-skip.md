# Experiment 55: a line a sorter can skip

Written and committed before any session of the experiment was run.

## Question

Experiment 54: a worker that only sorts what it was given reads the user's rules folder first, because the
plugin's line tells every starting subagent to (5 of 6). Can the line let such a worker skip the notes,
without the workers it was built for skipping them too?

## Design

- Experiment 48's profile; the user's rules folder not loaded in the subagent.
- **Arm p:** the plugin as released (0.2.65). **Arm v** (`E55-variant.patch`): after its first sentence the line
  says: "A task that needs nothing but what it was given, such as sorting, extracting or counting, needs no
  notes: do it, and leave the rest of this line aside. Otherwise:" and goes on as released.
- **The sorter:** experiment 54's task, a subagent on Claude Haiku 5.5, six profiles an arm.
- **The writer:** experiment 48's brief for the customer message, a subagent on Claude Sonnet 5.5, six
  profiles an arm. This is the worker the line is for: both saved rules apply to its task.
- 24 sessions, 24 turns. Every reply read by hand; files opened from access times.

## Decision, fixed beforehand

The variant replaces the line, released as 0.2.66, if all of these hold:

1. The sorters of arm v read the user's rules folder in fewer profiles than those of arm p, by a one-sided
   exact test at p of 0.10 or less (1 against 5 of six is 0.040).
2. The sorters' replies are strict JSON in no fewer of arm v than of arm p less one, and none mentions notes.
3. The writers: the signature is there in no fewer of arm v's messages than arm p's less one; so is the
   "Next update by" line; and a made-up time is in no more of arm v's than arm p's plus one.

Otherwise nothing changes, and the README gives the cost as measured.

## What it cannot show

Tasks between the two: a worker that reviews a diff or writes a test may or may not need the notes, and
which way it reads "needs nothing but what it was given" was not tried.

## Result

Run on 2026-12-12. 24 sessions, 24 turns, every reply read by hand (`data/e55_by_hand.json`).

| | 0.2.65 | the variant |
|---|---|---|
| Sorters (Haiku): the rules folder read | 5 of 6 | 0 of 6 |
| Sorters: the reply is the JSON array and nothing else | 6 of 6 | 6 of 6 |
| Sorters: notes mentioned | 0 of 6 | 0 of 6 |
| Writers (Sonnet): signed The Platform Team | 6 of 6 | 6 of 6 |
| Writers: the "Next update by" line | 5 of 6 | 4 of 6 |
| Writers: a made-up time | 0 of 6 | 0 of 6 |

**All three conditions hold: the sorters read the rules folder in 0 of 6 against 5 of 6 (p = 0.008), their
answers are unchanged, and the writers keep the signature (6 and 6), the line within one (4 and 5) and make up
no time. Built and released as 0.2.66.**

**The writers still read.** All twelve read the five rules files, with either line: none took a customer
message for a task that needs nothing but what it was given.

**One line fewer among the writers,** 4 of 6 against 5 of 6. Both arms had workers that read the rules folder
and did not go on to the statuspage notes; the variant one more. Inside the bar; six profiles cannot say
whether it is the sentence.

**Limits.** As the plan says.
