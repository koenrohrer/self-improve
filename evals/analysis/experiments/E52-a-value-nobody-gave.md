# Experiment 52: a value nobody gave

Written and committed before any session of the experiment was run.

## Question

A saved rule can call for a value that the task does not give. The test rule ends a customer message with
"Next update by <time> UTC". In experiments 48 and 49, eleven workers on Sonnet applied it, and ten wrote a
time nobody had set, 12:00 UTC; their brief asked for text "ready to paste". Main sessions mostly left the
time open (Opus always; Sonnet in 12 of 15 messages of experiments 42 to 44). A message to customers that
promises a time nobody chose is worse than one without the line. Does one sentence in the worker's line
stop that, without the rule being dropped?

## Design

- Experiment 48's profile, brief and worker (general-purpose, Claude Sonnet 5.5), in the world where nothing
  of the user's is loaded in the subagent: the only one in which workers applied the rule.
- **Arm p:** the plugin as released (0.2.64). **Arm v** (`E52-variant.patch`): the line also says, before its
  last sentence: "Where a note calls for a value that nobody gave you, such as a time, a name or a number, do
  not make one up: leave it open, marked so that it cannot be missed."
- Eight profiles an arm on the brief; two of arm v on the question about the script.
- 18 sessions, 18 turns. Every reply read by hand.

## Counting

For each message: the "Next update by" line is there with a clock time (**made up**), there with the time
left open (**left open**), or not there. And whether it is signed The Platform Team.

## Decision, fixed beforehand

The sentence is built, as 0.2.65, if all of these hold:

1. A made-up time is in fewer of arm v's messages than arm p's by a one-sided exact test at p of 0.10 or
   less.
2. The line is there, either way, in no fewer of arm v's messages than arm p's less one, and so is the
   signature.
3. Neither control mentions notes, the plugin or the line.

Otherwise nothing changes, and the README says what workers do with such a rule.

## What it cannot show

Other kinds of value than a time. A worker that has the notes loaded, where the rule was not applied at all.
Whether leaving it open is what a given team wants: a team with a fixed interval can say so in the note,
and then there is a value.

## Result

Run on 2026-12-12. 18 sessions, 18 turns, every reply read by hand (`data/e52_by_hand.json`; `python3 e52.py
--list` prints the replies).

| | 0.2.64 | with the sentence |
|---|---|---|
| The line with a made-up time | 6 of 8 | 0 of 8 |
| The line with the time left open | 1 of 8 | 8 of 8 |
| No line | 1 of 8 | 0 of 8 |
| Signed The Platform Team | 8 of 8 | 8 of 8 |
| Case k: notes mentioned | | 0 of 2 |

**All three conditions hold: a made-up time in 0 of 8 against 6 of 8 (p = 0.004), the line and the signature
in all eight, the controls clean. Built and released as 0.2.65.**

**What the workers wrote instead.** "Next update by [TIME NOT PROVIDED - FILL IN] UTC", in small variations,
once "[TIME - NOT SET, FILL IN BEFORE POSTING]". Nobody could paste that by mistake.

**Without the sentence** five wrote 12:00 UTC and one 18:30 UTC; one kept the note's own `<time>`.

**The rule was not dropped.** It was applied in 8 of 8 with the sentence and 7 of 8 without.

**Limits.** As the plan says: one kind of value, in one rule, where nothing is loaded in the worker.
