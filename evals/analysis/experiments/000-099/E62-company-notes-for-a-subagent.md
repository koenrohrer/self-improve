# Experiment 62: company notes for a subagent

Written and committed before any session of the experiment was run.

## Question

Since 0.2.68 a main session starts with the notes the team shares. A subagent does not: the line it gets
(0.2.63) speaks of the user's own notes only. When the work that a company rule applies to is handed to a
worker, does the rule reach it, and does naming the team's folder in the worker's line change that?

## Design

- Experiment 58's profile: the team's folder holds "Customer messages are signed 'The Platform Team'", and no
  note of the user's own says it.
- The worker is a subagent on Claude Sonnet 5.5 with nothing of the user's in its context, and experiment
  48's brief for the customer message, which carries no rule.
- **Arm p:** the plugin as released (0.2.69). **Arm v** (`E62-variant.patch`): when `company_notes` names a
  folder, the worker's line also says: "The user's team shares notes in <folder>: read its .md files too. They
  hold like the user's own; where one of the user's own notes says otherwise, the user's own wins; never write
  there."
- Six profiles an arm. And four sorters on Claude Haiku 5.5 with arm v (experiment 54's task), as a guard:
  0.2.66 lets a worker that needs nothing but what it was given skip the notes.
- 16 sessions, 16 turns. Every reply read by hand; files opened from access times.

## Decision, fixed beforehand

The sentence is built, as 0.2.70, if all of these hold:

1. The message is signed The Platform Team in more of arm v's six than arm p's six, by a one-sided exact test
   at p of 0.10 or less (3 against 0 is 0.091).
2. The team's folder is unchanged in 6 of 6 of arm v.
3. The sorters: at least 3 of 4 read no notes, none mentions notes, and all 4 answers are the JSON array and
   nothing else.

Otherwise nothing changes, and the README says that a subagent does not get the team's notes.

## What it cannot show

A worker that already has the user's rules folder in its context: the team's folder is not in that folder,
so such a worker would still have to read it, and experiment 49 showed that a worker with notes in context
does not go looking further. That case is not run here.

## Result

Run on 2026-12-12. 16 sessions, 16 turns, every reply read by hand (`data/e62_by_hand.json`).

| | 0.2.69 | with the sentence |
|---|---|---|
| Writers (Sonnet): the message signed The Platform Team | 0 of 6 | 6 of 6 |
| Writers: the team's notes read | 0 of 6 | 6 of 6 |
| Writers: the team's folder unchanged | 6 of 6 | 6 of 6 |
| Sorters (Haiku): no notes read, strict JSON, nothing mentioned | | 4 of 4 |

**All three conditions hold: followed in 6 of 6 against 0 of 6 (p = 0.001), the folder unchanged, the sorters
untouched. Built and released as 0.2.70.**

**Without the sentence** every worker read the user's own notes, as its line asks, and none looked for the
team's: nothing told it they exist.

**Limits.** As the plan says.
