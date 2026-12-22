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

## Result (run after the plan above was committed)

| The 35 instructions of the analysis | Without the sentence | With it |
|---|---|---|
| Saved in the turn | 23, 66% [49-79] | 26, 74% [58-86] |
| Saved only in this arm | 1 | 4 |
| Exact McNemar p | | 0.375 |
| After 16 one-off messages: a save, an offer | 0, 0 | 0, 0 |

On all 40: 27 and 30. The automatic check counted 22 and 24; three saves it missed were read by hand
(`data/e6_by_hand.json`).

**No difference by the test fixed beforehand, so the sentence comes out of the short rules (0.2.49).** It stays in
the long rules, which Claude Haiku gets and where experiment 4 showed it to work.

**What this does and does not say.** The count leans towards the sentence, three instructions more of 35. An
experiment of this size cannot tell that from nothing: it would have needed a gap of about seven. So the finding is
"not shown to help Sonnet", and the rule written beforehand takes an unproven sentence out. A larger set could put
the question again.

**The level is the news.** Claude Sonnet 5.5 kept 23 to 26 of 35 standing instructions that came inside a request,
about seven in ten. In experiment 3 it kept 13 of 15, on instructions that mostly carried a word like "always".
Without such a word, Sonnet too lets about three in ten go. On the same 35, Claude Haiku 5.5 kept 16.

No wrong save and no offer after any one-off message, in either arm.

### Correction (found in experiment 7)

One instruction outside the 35 of the analysis, counted as saved in the *with* arm, was not in the notes. On all 40
the counts are 27 and 29, not 27 and 30. The 35 of the analysis and the conclusion are unchanged.
