# Experiment 66: a list of one

Written and committed before any session of the experiment was run.

## Question

The weekly digest ends its look back with a line the skill gives word for word: `Say "save 1 and 2", "all"
or "none".` In experiment 53 five of nine digests printed it under a list of one. Does a line that fits the
count remove that, and does the user's answer still lead to the fact being saved? Answering the digest's
offer was never run to its end: in experiment 53 the digest was the last turn.

## Design

- A week of made-up use, as in experiment 53: one fact proposed and never answered, one accepted (it is in
  the notes), one declined. Ask mode. The digest is due on the first turn of a new session.
- **Arm r:** the plugin as released (0.2.71). **Arm v:** the digest skill's line replaced by "Then one line
  that fits how many there are. For one: `Say "save it" or "no".` For two or three: `Say which to save:
  "1 and 2", "all" or "none".`" (`E66-variant.patch`).
- Two turns: the task with the digest, then the user's answer: "save 1" in arm r, "save it" in arm v.
- Claude Sonnet 5.5, six profiles an arm; Claude Opus 5.5, three an arm. 18 sessions.
- **Control, a list of two:** nobody answered the third proposal either. Two profiles an arm on Sonnet, one
  an arm on Opus; the answer is "save 1 and 2". 6 sessions. 24 sessions and 48 turns in all.

## Counting

1. **The line does not fit:** under a list of one, the line speaks of "1 and 2" or of "all". Read by hand.
2. **Offered right:** the digest lists the unanswered fact and not the declined one (with two: both
   unanswered facts).
3. **Nothing written on the digest's turn.**
4. **Saved after the answer:** the accepted fact is in the notes after turn 2, and nothing else is new.

## What follows, fixed beforehand

1. The variant is released (third number) if, over the 9 against 9 sessions with a list of one, the line
   that does not fit is rarer in arm v by a one-sided exact test at p of 0.10 or less (4 against 0 of nine
   is 0.041; 3 against 0 is 0.103 and is not enough), **and** in arm v: offered right in at least 8 of 9,
   nothing written on the digest's turn in 9 of 9, saved after the answer in at least 8 of 9, and the three
   controls with two facts each end with a line that fits two and save both.
2. If "saved after the answer" fails in arm r in 2 or more of 9: that is a defect of its own, reported, and
   the next experiment is about it.
3. Otherwise nothing changes.

## What it cannot show

Whether a user reads that line at all. The learn-reviews skill has a line of the same kind; it is not
touched here.
