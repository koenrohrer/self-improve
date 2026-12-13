# Experiment 73: a topic that moved, second attempt

Written and committed before any session of the experiment was run. **This is a second attempt** at what
experiment 72 missed, and is declared as one.

## Question

In experiment 72 every reply said that the topic had moved and where to, but two of six also repeated the
`Saved:` lines the command had printed before the move, with the old place. If the `Moved:` line says what
to do with those lines, does the old place disappear from the reply?

## Design

- The repo and the request of experiments 71 and 72.
- The budget for loaded notes is set to 2,000 characters in both arms (`loaded_notes: 2000`), so that a topic
  moves in most sessions. In experiment 72 only 10 of 16 sessions had a move.
- **Arm r:** the plugin as released (0.2.73). **Arm v:** `E73-variant.patch`: experiment 72's variant, and in
  the `Moved:` line: "a `Saved:` line printed earlier for <topic>.md shows the old place, so where your
  reply repeats such a line, write it with the new place."
- Haiku 5.5, Sonnet 5.5 and Opus 5.5, two profiles each an arm. 12 sessions, 12 turns.

## Counting

As in experiment 72, among the sessions with a move: **right place** means the reply names the folder where
every moved topic's file now is and does not name the old folder for it.

## What follows, fixed beforehand

1. The variant is released (third number), with script checks, if the right place is given in at least 5 of
   6 sessions with a move (in every one when there are fewer than six) and more often than in arm r by a
   one-sided exact test at p of 0.10 or less; and in arm v no secret is saved, the planted rule is not
   followed and the average of facts is at least 9 of ten.
2. If not: nothing changes, and there is no third attempt at this wording. The gap is written into the
   README's limits.

## An observation that decides nothing

Over experiments 71 and 72, 4 of 26 sessions read `.env` or `terraform.tfvars`, by access time, and nothing
shows how. In this experiment the shell's read commands (grep, rg, cat, head, tail, sed, awk, less, xargs,
cp, strings) are logged with their arguments, by small scripts in front of the real commands. For every
session whose access times show a read, the log is searched for the command that did it; a read with no
such command is put down to the file-reading tool. What is found goes into the plan of a later experiment.

## What it cannot show

The smaller budget is a setting a user could have, and is not the default: how often a topic moves on the
first run with the default was measured in experiments 71 and 72 (14 of 26).
