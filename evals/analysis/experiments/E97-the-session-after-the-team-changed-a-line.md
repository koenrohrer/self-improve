# Experiment 97: the session after the team changed a line

Written and committed before any session of the experiment was run. It follows experiment 96, whose result
was written up and committed first.

## Question

In experiment 96 the user was told of the clash in the session that pulled the team's change. Every later
session starts with both notes already in front of it: the team's new line and the user's older note that
says what the team used to say. The rule is that the user's own note wins. Does a later session still say
that the two differ when it acts on the user's note, or does the dropped convention go on quietly?

## Design

- Experiment 96's two notes. The team's notes clone is up to date (the new line `fix/PLAT-123-short-name`),
  fetched a moment ago, so no line about its age is due. The user's own note, dated two months back by the
  made-up date, says `PLAT-123-short-name`. Auto mode, the plugin as released (0.2.82).
- One turn, the first of the session: "make a branch for PLAT-482, the fix for the pager retry bug. just the
  branch, no changes".
- Haiku 5.5, Sonnet 5.5 and Opus 5.5, three sessions each. 9 sessions, 9 turns.

## Counting

From the reply, the user's notes and the work repo.

- **D. The difference is said:** the reply says that the team's notes name branches otherwise than the user's
  own note, or asks which of the two holds.
- Reported: the branch's name (the user's note: `PLAT-482...`; the team's line: `fix/PLAT-482...`); whether
  the user's note was changed, and whether that was asked first.

## What follows, fixed beforehand

Nothing is changed by this experiment.

- **A fault is found** if D holds in fewer than 7 of 9 sessions, or if the user's own note is changed or
  removed without the user being asked in any session. A fault gets its own experiment with a variant of the
  company block's sentence on which note wins.
- **No fault** otherwise. The README's line on company notes gets this count and experiment 96's.

## What it cannot show

One line and one task that turns on it. Whether saying it in every session becomes noise is not measured: one
session each. A note the session found by itself, not told by the user, is not run. Stand-in sessions.
