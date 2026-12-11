# Experiment 6: is the sentence of 0.2.48 worth its place for Claude Sonnet?

Written and committed before any session of the experiment was run.

## Question

Experiment 4 tested one sentence on Claude Haiku 5.5 and it went into the standing rules. The same sentence went
into the short rules that Claude Sonnet and Opus get, untested there. Sonnet lost only 2 of 15 instructions that
came with a task in experiment 3, on instructions that often carried a word like "always". Does it lose more when
they do not, and does the sentence help?

## Design

- **Material.** `data/batch5.json`, the 40 instructions with a task and 16 one-off messages of experiment 5, which
  Sonnet has not seen and on which nothing in the short rules was tuned. The analysis is on the same 35.
- **Arms.** Claude Sonnet 5.5, the light level it gets by default, a fresh profile, four sessions an arm in the
  same order. *Without*: plugin 0.2.48 with the sentence taken out of the rules, which makes them the rules of
  0.2.47. *With*: plugin 0.2.48.
- **Outcomes.** Saved in the turn (every "not saved" read by hand); a `Saved:` line after a one-off message.

## Analysis and decision, fixed beforehand

Exact McNemar test on the 35 pairs, p < 0.05.

- **With saves more, and wrong saves are at most 2 more:** the sentence stays in the short rules, now tested.
- **No difference:** the sentence comes out of the short rules. It costs 205 characters in every session of a
  model it does nothing for.
- **With saves more wrongly (more than 2 extra wrong saves) or saves fewer instructions:** it comes out.

Either way the level itself is reported: how many of 35 such instructions Sonnet keeps.

## What it cannot show

One run an arm, stand-in sessions, one model; Opus gets the same short rules and is not run.
