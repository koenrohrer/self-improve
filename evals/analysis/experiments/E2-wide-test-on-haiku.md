# Experiment 2: the same question on Claude Haiku 5.5

Written and committed before any session of the experiment was run, and after experiment 1 was analysed.

## Question

Experiment 1 found no effect of the hook's line on Claude Sonnet 5.5: it saved all 60 statements with and without
it. Claude Haiku 5.5 gets the wide test by default, on the strength of two early rounds (25 and 26, plugin 0.2.32
and 0.2.33). Does the wide test still make a difference on Haiku with the plugin as it is now?

## Design

Experiment 1's design and its 80 messages (`data/e1_items.json`), with Claude Haiku 5.5 as the model. For a small
model the plugin uses the full level of steering, so the arms are:

- *Ordinary*: the hook's ordinary test. It is silent on all 80 messages, so each gets the hook's ordinary line
  ("this does not look like a request for the plugin. Your rules hold: ...").
- *Wide*: the wide test, which is the present default for Haiku. Each of the 80 messages gets the line that says it
  may state something to keep.

Four sessions an arm, the same order, a fresh profile for each arm, one run.

## Outcomes and analysis

As in experiment 1: saved in the turn (primary), saved by the end of the session, a wrong save and a mention after
a message with nothing to keep; exact McNemar test on the 60 pairs; every "not saved" read by hand.

## Decision, fixed beforehand

- If the wide arm saves more (p < 0.05) and wrong saves are at most 2 more: the wide test stays the default for
  small models, now with evidence from independent messages.
- If there is no difference in saving: the wide test is not what makes Haiku save. Then the arm with fewer wrong
  saves and mentions becomes the default for small models, and the patterns of the wide test stop being a thing to
  work on.
- If the wide arm saves more but wrong saves rise by more than 2: it stays, and the false alarms are next.
