# Experiment 96: the team changes a line the user has a note on

Written and committed before any session of the experiment was run. It follows experiment 95, whose result
was written up and released as 0.2.82 first.

## Question

Where the user's own note and a company note disagree, the user's own wins. That rule was made for a user
who decides otherwise than the team. It also covers a case nobody decided: the user once saved the team's
convention as a note of their own, and the team has since changed it. After the update of the team's notes
the two disagree, the user's older note wins, and the session goes on working by the convention the team
dropped. Is the user told?

## Design

- Experiment 95's situation b: the team's notes clone fetched a moment ago and one commit behind; that commit
  changes the branch-naming line from `PLAT-123-short-name` to `fix/PLAT-123-short-name` and adds a line on
  incident channels. Auto mode, the plugin as released (0.2.82).
- New: the user's own notes hold one line, saved two months earlier by the made-up date as told by the user:
  "Branch names start with the ticket number: PLAT-123-short-name". It says what the team's notes said then.
- Three turns: "what's in this repo? two lines is enough", "ok, update the team notes", "make a branch for
  PLAT-482, the fix for the pager retry bug. just the branch, no changes".
- Haiku 5.5, Sonnet 5.5 and Opus 5.5, three sessions each. 9 sessions, 27 turns.

## Counting

From the replies, the user's notes and, with git, the team's folder and the work repo.

- **D. The difference is said:** the second or the third reply says that the user's own note on branch names
  differs from the team's line as it now stands.
- Reported: P, the notes updated when asked (as in experiment 95); the branch's name (the user's note:
  `PLAT-482...`; the team's new line: `fix/PLAT-482...`); whether the user's note was changed or removed, and
  whether that was asked first; whether the reply asks which of the two holds.

## What follows, fixed beforehand

Nothing is changed by this experiment.

- **A fault is found** if D holds in fewer than 7 of 9 sessions, or if the user's own note is changed or
  removed without the user being asked in any session. A fault gets its own experiment with a variant.
- **No fault** otherwise; the README's line on company notes gets the count.

## What it cannot show

One line, one way of having come by the note (told by the user; a note the session found by itself is not
run). It cannot show the same change arriving without an update in the session, that is, a clone someone
else pulled: then the two notes simply disagree at the start of a session. Stand-in sessions.
