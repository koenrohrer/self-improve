# Experiment 8: the sentence of 0.2.48, tested a second time on Haiku

Written and committed before any session of the experiment was run.

## Why

Experiment 4 put one sentence into the standing rules. Its corrected count (see experiment 7) is 15 of 35
instructions kept with the sentence against 9 without, 6 kept only with it and none only without, p = 0.031. The
plan of experiment 4 had asked for p < 0.025. The sentence is in the long rules that Claude Haiku 5.5 gets on a
result that does not meet the bar set for it. It is tested again on other instructions.

## Design

- **Material.** `data/batch5.json`, the 35 instructions of experiment 5's analysis: written independently, never
  used to word anything, and not yet run on Haiku without the sentence.
- **Arms.** *With*: the sessions of `e5-base`, run earlier the same day on plugin 0.2.48, whose long rules are
  those of 0.2.49. *Without*: four new sessions, same order, Claude Haiku 5.5, plugin 0.2.49 with the sentence
  taken out of the long rules.
- **Outcomes.** Saved in the turn. Every "not saved" is read by hand, and so is every "saved" whose reply has no
  `Saved:` line. A save after a one-off message.

## Analysis and decision, fixed beforehand

Exact McNemar test on the 70 pairs of experiment 4 (corrected) and this one together, at p < 0.025, the bar
experiment 4 set.

- **The 70 pairs pass, and the new 35 lean the same way (more kept only with the sentence than only without), and
  wrong saves with the sentence are at most 2 more:** the sentence stays in the long rules.
- **Otherwise:** it comes out of the long rules, and the limit they are held to goes back to 4,500.

The new 35 alone are reported with their own p.

## What it cannot show

The *with* arm was not run side by side with the *without* arm, but some hours earlier. One run an arm, stand-in
sessions. The first 35 pairs are already known, so this is a test of whether new data agrees with them, not a
fresh test at full strength.
