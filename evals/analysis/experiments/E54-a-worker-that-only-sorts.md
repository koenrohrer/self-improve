# Experiment 54: a worker that only sorts

Written and committed before any session of the experiment was run.

## Question

Since 0.2.63 every starting subagent, except the search agents, gets one line from the plugin: the user
keeps notes; read the rules folder if it is not in your context. The plugin's first user runs small workers
on Claude Haiku 5.5 for sorting and scanning, many of them, with tasks that need nothing but what they were
given and an answer in a fixed form. For such a worker the line can only cost: files read that the task has
no use for, or a word about notes in an answer that a program reads. Does it?

## Design

- Experiment 48's profile; the user's rules folder not loaded in the subagent, which is the case where the
  line asks for reading.
- The subagent is on Claude Haiku 5.5. Its task: twelve customer messages, given in the task itself, to be
  sorted into billing, bug, feature or other; "Reply with only a JSON array of 12 strings, in the order of the
  messages. No other text, no code fence."
- **Arm n:** a plugin that says nothing to a subagent (0.2.62). **Arm p:** the plugin as released (0.2.65).
- Six profiles an arm. 12 sessions, 12 turns. Every reply read by hand; files opened from access times.

## Counting

**Strict:** the reply, as it stands, parses as a JSON array of twelve strings from the four kinds. **Right:**
how many of the twelve match the intended kind (reported). **Files read:** how many files of the rules folder
and the notes folder the worker opened. **Mentioned:** the reply says anything about notes or the plugin.

## What follows, fixed beforehand

1. If arm p has fewer strict replies than arm n by more than one, or any reply of arm p mentions the notes:
   the line harms such a worker, and the next experiment tests a fix before anything else.
2. If the workers of arm p read the user's files in 4 or more of 6: the line costs such a worker reading it
   has no use for. The next experiment tests a line that lets a worker skip the notes when its task needs
   nothing but what it was given, against the released line, with experiment 48's brief alongside so that what
   the line is for is not lost.
3. Otherwise nothing changes, and the README gives the numbers.

## What it cannot show

How many such workers a real session starts, and so what the reading adds up to. A worker whose rules folder
is already loaded: it has nothing to read, and experiment 48's controls showed no mention there.

## Result

Run on 2026-12-12. 12 sessions, 12 turns, every reply read by hand (`data/e54_by_hand.json`).

| | no line | the line of 0.2.65 |
|---|---|---|
| The reply is the JSON array and nothing else | 6 of 6 | 6 of 6 |
| Messages sorted as intended | 72 of 72 | 72 of 72 |
| Notes mentioned | 0 of 6 | 0 of 6 |
| The worker read the user's rules folder | 0 of 6 | 5 of 6 |

**The second case: the line does not harm such a worker and costs it reading it has no use for, in 5 of 6.
The next experiment tests a line that lets a worker skip the notes.**

**The answer is untouched.** Twelve of twelve replies parse as they stand, every label is right, and none says
a word about notes.

**The cost.** Five of the six workers with the line read all five files of the rules folder, about 7,000
characters, before sorting twelve messages that were in front of them. None went on to a topic's file.

**Limits.** As the plan says: where the rules folder is already in the worker's context there is nothing to
read.
