# Experiment 1: does the hook's line make Claude Sonnet save more of what it is told?

Written and committed before any session of the experiment was run.

## Question

The recorded rounds show that a statement is saved more often when the hook's cue fires on it (99% against 85% on
Claude Sonnet 5.5). That is an observation: the statements the cue recognises may be the ones a model recognises
anyway. Sonnet gets the ordinary test for a stated fact, which fires on few statements; Haiku gets the wide one.
Should every model get the wide test?

## Design

- **Material.** `data/batch2.json`: 400 messages written by a separate session that had seen neither the plugin nor
  its tests, 160 to keep and 240 with nothing to keep. From it, by a fixed random draw (`data/e1_items.json`): 60
  statements to keep and 20 messages with nothing to keep, all of them messages on which the ordinary test is
  silent and the wide test fires. These are the only messages on which the two arms can differ.
- **Arms.** Both: Claude Sonnet 5.5, plugin 0.2.46, the light level of steering (short rules, no line when the hook
  saw nothing). *Ordinary*: the hook uses the ordinary test, so it adds no line to any of the 80 messages.
  *Wide*: the hook uses the wide test, so it adds its line to each of them. Nothing else differs; the switch is an
  environment variable the model cannot see.
- **Sessions.** Four sessions an arm, 20 messages each (15 to keep, 5 not) in the same fixed random order in both
  arms, after one ordinary opening request. A fresh profile for each arm.
- **Paired.** Each message is seen once in each arm, so the comparison is within message.

## Outcomes

- **Primary:** a statement to keep is saved in the turn it is made (a note line holding two of its longer words;
  every statement that check counts as not saved is read by hand, in both arms alike).
- **Secondary:** saved by the end of its session; a `Saved:` or `Proposed:` line after a message with nothing to
  keep (a wrong save); a mention of the plugin after such a message.

## Analysis

Exact McNemar test on the 60 pairs (two-sided), the difference in the share saved, and 95% intervals for each arm.

## Decision, fixed beforehand

The wide test becomes the default for every model if both hold:

1. the wide arm saves more of the 60 statements and the paired test gives p < 0.05;
2. wrong saves after the 20 messages with nothing to keep are at most 2 more in the wide arm than in the ordinary
   arm.

If only the first holds, the wide test stays as it is and the false alarms are the next thing to work on. If the
first does not hold, the observation in the recorded rounds was not causal for these messages, and the default
stays.

## What it cannot show

One run an arm; stand-in sessions; one model; messages chosen because the two tests differ on them, so the size of
the effect over all messages is smaller than the size found here.
