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
