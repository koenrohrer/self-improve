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
