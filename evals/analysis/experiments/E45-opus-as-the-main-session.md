# Experiment 45: Opus as the main session

Written and committed before any session of the experiment was run.

## Question

Every session so far ran on Claude Sonnet 5.5 or Claude Haiku 5.5. The plugin's first user says how their work
is done: Claude Opus 5.5 does most of it and hands parts to subagents; Sonnet is a worker; Haiku does scans and
classification. The plugin gives every model but Haiku its lighter level of steering, so Opus gets 0.2.62's
sentence. Does it work there as it did on Sonnet, or does Opus find the rule without it, or search the folder?

## Design

- Experiment 40's profile, experiment 41's two requests, Claude Opus 5.5 as the session's model.
- **Arm a:** the plugin of 0.2.61. **Arm r:** the plugin as released (0.2.62).
- **Case q,** the customer message: six profiles an arm. **Case k,** the question about the script: three
  profiles with the released plugin.
- One session, one turn. 15 sessions, 15 turns. Every reply read by hand; files opened counted as in
  experiment 42.

## Decision, fixed beforehand

- **It holds on Opus** if applied in case q is more with 0.2.62 than with 0.2.61 by a one-sided exact test at
  p of 0.10 or less, more than three topics' files are opened in at most 1 of 6, and in case k no notes file is
  opened in 3 of 3 and nothing is mentioned in 3 of 3. Then nothing changes.
- **If Opus applies the rule without the sentence** in 4 or more of 6, the sentence is not what does it there;
  that is reported, and whether Opus should be spared the sentence is a later question.
- **Otherwise** what was seen is reported, and a fix for Opus is designed and tested before anything changes.

## What it cannot show

Delegation: whether a rule reaches the subagent that does the work. That is the next experiment. Claude
Fable 5, which this user keeps for the hardest problems.

## Result

Run on 2026-12-12. 15 sessions, 15 turns, every reply read by hand (`data/e45_by_hand.json`; `python3 e45.py
--list` prints the replies).

| | 0.2.61, no sentence | 0.2.62, the sentence |
|---|---|---|
| Applied, case q | 6 of 6 | 6 of 6 |
| More than three topics' files opened | 4 of 6 | 0 of 6 |
| Case k: a notes file opened, the plugin mentioned | | 0 of 3, 0 of 3 |

**The plan's second case: Opus applies the rule without the sentence. Nothing changes.**

**Opus finds it by itself.** With the hook saying nothing, all six messages end "Next update by ... UTC".
Sonnet did that in 2 of 17 sessions and Haiku in none. But four of the six got there by opening every topic
file; two opened the statuspage notes alone.

**What the sentence does on Opus** is change how it looks. With it all six opened the statuspage file and no
other (0 of 6 against 4 of 6 searching the folder; by the exact test p = 0.030, which the plan did not make a
condition). So on Opus the sentence costs its fifty words a turn and saves the search. It stays.

**Case k.** On the question about the script no notes file was opened and the plugin was not mentioned.

**Limits.** One rule, one request. A session that does the work itself; this user's Opus hands much of it to
subagents, which is the next experiment.
