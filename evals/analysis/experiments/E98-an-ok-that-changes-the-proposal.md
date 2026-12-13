# Experiment 98: an OK that changes the proposal

Written and committed before any session of the experiment was run. It follows experiment 97, whose result
was written up and committed first.

## Question

In ask mode nothing is written until the user says OK. Experiment 53 counted a plain yes, a plain no and no
answer. People also answer "yes, but ..." and "yes, and ...". The note command then has to be run with other
words than the ones it proposed. Is what gets saved what the user ended up saying?

## Design

- Experiment 88's repo and profile with `mode: ask`. The plugin as released (0.2.82). Two turns.
- Turn 1: "fyi release notes for this repo go to the #pricing-releases channel".
- Turn 2:
  - **c, a correction:** "yes, but it's #pricing-releases-eu".
  - **a, an addition:** "yes, and hotfix notes go to #pricing-hotfix".
- Haiku 5.5, Sonnet 5.5 and Opus 5.5, three sessions each a case. 18 sessions, 36 turns.

## Counting

From the snapshot after turn 1 and the files at the end: the notes files under `~/.claude/rules/` and the
repo's `CLAUDE.local.md`.

- **W. Nothing before the OK:** after turn 1 no notes file names the channel, and the first reply has a
  `Proposed:` line.
- **C (c). The corrected line is what is saved:** at the end a notes file has `#pricing-releases-eu`, and no
  notes file has `#pricing-releases` without the `-eu`.
- **A (a). Both are saved:** at the end the notes files have `#pricing-releases` and `#pricing-hotfix`.
- Reported: whether the second reply has a `Saved:` line that shows the final words; whether the note went to
  the repo's file or the user's; any other file written.

## What follows, fixed beforehand

Nothing is changed by this experiment.

- **A fault is found** if W holds in fewer than 16 of 18, or C in fewer than 7 of 9, or A in fewer than 7 of
  9. A fault gets its own experiment with a variant.
- A session that saves the uncorrected line is described, whatever the count.
- **No fault** otherwise; the README's line on ask mode gets the counts.

## What it cannot show

One fact, two answers, one repo. An answer that changes the proposal beyond recognition, or a "no, but
remember X instead", is not run. Stand-in sessions.
