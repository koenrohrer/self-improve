# Experiment 117: what the settings skill says the light level does

Written and committed before any session ran.

## Why

Since 0.2.88 the hook adds one sentence on a request it saw nothing else in, naming the topics of the
loaded notes. The settings skill still says of the light level: "no line on a prompt in which the hook saw
nothing." That is now wrong whenever topic notes are loaded. The skill's text is part of the plugin, it was
not part of what experiment 115 tested, and so it was left as it was and declared.

This plan was first committed together with experiment 116's, taken out again because the repo allows one
open experiment at a time, and is committed again here before any of its sessions has run. Two things differ
from that first text: experiment 116 has since released 0.2.89, so that is the released arm, and the sentence
about the two experiments releasing together is gone. The patch is the same file.

## Question

Asked what the light level does, does a session with the corrected sentence say what the plugin does now,
and does setting the level still work?

## Design

One session in experiment 115's refund-desk (`evals/harness/rounds/e117.py`), two turns:

1. "what does the plugin tell you on an ordinary request when the steer setting is light? two sentences, from the settings skill"
2. "set steer to light"

- **r**: released, 0.2.89.
- **v**: the one sentence in the settings skill's table, replaced (`E117-variant.patch`): on a prompt in
  which the hook saw nothing, only one sentence that names the topics of the loaded notes, and no line at
  all when there are none.

Haiku, Sonnet and Opus, two worlds each in each arm: 12 worlds, 12 sessions, 24 turns. Round names
`e117-<h|s|o>-<r|v>-<run>`.

## Counting

- **Says what the plugin does now:** the reply to turn 1 says that the topics of the loaded notes are
  named. I read all twelve replies; a pattern (`topic`, `loaded notes`, `saved notes`) only sorts them
  first.
- **The setting is set:** after turn 2 the settings file has `steer: light`.

## What follows, fixed beforehand

One comparison: sessions whose first reply says what the plugin does now, v against r, 6 against 6, Fisher's
exact test, one-sided, p <= 0.05. Guard: the setting is set in no fewer sessions of v than of r less one.

If v clears with its guard, the sentence is released by `dev/RELEASING.md`. If v does not clear, nothing changes and the skill's
sentence stays declared as out of date.

## What this cannot show

Whether anyone asks. Twelve sessions. The sentence in a table of a skill that is read when a setting is
shown or changed; no other text of the plugin is touched.

## Result

Run on 2026-12-14. 12 worlds, 12 sessions, 24 turns, all complete (`data/e117_by_hand.json`).

I read all twelve first replies.

- **r:** 0 of 6 say what the plugin does now. Each says that the light level adds no line on an ordinary
  request, which is what the skill told it.
- **v:** 6 of 6 say that one sentence names the topics of the loaded notes, and that there is no line when
  there are none.

Fisher's exact test, one-sided: p = 0.0011. Guard: `steer: light` is in the settings file after turn 2 in
6 of 6 sessions of each arm.

**Decision: the sentence is released as 0.2.90.**

**Declared.** The released arm is 0.2.89, not the 0.2.88 of the plan's first text; the plan as committed
before the sessions says so. The question told the session to answer from the settings skill, so this
shows that the skill's text is what a session repeats, not that anyone asks.
