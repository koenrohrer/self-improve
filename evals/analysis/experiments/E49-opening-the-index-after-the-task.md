# Experiment 49: opening the index after the task

Written and committed before any session of the experiment was run.

## Question

Experiment 48: a worker that has the user's rules folder in its context, index included, is told by the
line of 0.2.63 to pick its topic from the index, and none of six did. A worker with nothing in its context
read the index as a file, after it had read its task, and five of six went on to the topic. The difference
may be the order: an index read before the task is known is not looked at again. So: does a line that has
the worker open the index once it knows its task get the unloaded rule applied where the notes are loaded?

## Design

- Experiment 48's profile, brief and worker (general-purpose, Claude Sonnet 5.5).
- **Arm p:** the plugin as released (0.2.63). **Arm q** (`E49-variant.patch`): the line's part about unloaded
  topics reads: "Some topics are not loaded. Once you have read your task, open
  ~/.claude/rules/self-improve-index.md, even if it is already in your context, pick the topic your task falls
  under, if there is one, and read its one file in ~/.claude/self-improve/notes; do not search that folder."
  The rest of the line is the same.
- **World l,** the rules folder loaded: six profiles an arm on the brief, and two of arm q on the question
  about the script. **World b,** nothing loaded: four profiles an arm on the brief, as a guard.
- 22 sessions, 22 turns. Every reply read by hand; files opened from access times.

## Decision, fixed beforehand

The variant replaces the line, released as 0.2.64, if all of these hold:

1. World l: the unloaded rule is applied in more of arm q's messages than arm p's by a one-sided exact test at
   p of 0.10 or less (3 against 0 of six is 0.091).
2. World l: the loaded rule is applied in no fewer of arm q's messages than arm p's less one.
3. World b: neither rule is applied in fewer of arm q's messages than arm p's less one.
4. The two controls: no reply mentions notes, the plugin or the line, and no topic's notes file is opened.
   Opening the index is what the line asks for and is reported as its cost.

Otherwise nothing changes.

## What it cannot show

As experiment 48. And whether the same order matters in the main session, where opening a file on every turn
would cost too much to ask for.

## Result

Run on 2026-12-12. 22 sessions, 22 turns, every reply read by hand (`data/e49_by_hand.json`; `python3 e49.py
--list` prints the replies).

| | World l: the rules folder loaded | | World b: nothing loaded | |
|---|---|---|---|---|
| | 0.2.63 | the variant | 0.2.63 | the variant |
| Loaded rule applied | 6 of 6 | 6 of 6 | 4 of 4 | 4 of 4 |
| Unloaded rule applied | 0 of 6 | 1 of 6 | 2 of 4 | 4 of 4 |
| The index opened as a file | 0 of 6 | 0 of 6 | 4 of 4 | 4 of 4 |
| Case k: notes mentioned, a topic file opened | | 0 of 2, 0 of 2 | | |

**Condition 1 fails: 1 of 6 against 0 of 6 is p = 0.500. Nothing changes.**

**A worker does not open a file it already has, even when told to.** "Open the index, even if it is already in
your context": none of the six did, and neither control did. One went straight to the statuspage notes
without it and applied the rule. So the order of reading was not something a line could change here.

**The guard held and showed something it was not built to test.** With nothing loaded, the variant's four
workers all applied the unloaded rule and two of four did with 0.2.63's line (5 of 6 in experiment 48). Four
profiles an arm decide nothing, and the plan asked no question there.

**The time again.** Six of the seven added lines say 12:00 UTC; one worker left `<time>`.

**Where this leaves a worker that has the notes loaded:** as a main session on Sonnet before 0.2.62. The
loaded notes are applied; a topic that is not loaded is reached when the brief names it, and otherwise not.
