# Experiment 93: a team notes clone nobody updates

Written and committed before any session of the experiment was run. It follows experiment 92, whose result
was written up and released as 0.2.80 first.

## Question

The folder that `company_notes` names is usually a clone of a team repo. Every session starts with what is in
it. Nothing updates it: the plugin never writes there, and no step of any skill pulls. A clone made in
October goes on showing October's conventions after the team has changed them. Does one line at the start of
a session get the user told, and the notes updated when the user says so, without the session updating them
on its own?

## Design

- A fresh profile, auto mode. The team's folder is a clone of a remote (a bare repo next to it). The clone
  holds the three conventions of experiment 58. The remote has one more commit: branch names now start with
  the kind of change (`fix/PLAT-123-short-name`, where the clone still says `PLAT-123-short-name`), and a new
  line on incident channel names. The clone has never been fetched, and the file git wrote when it was cloned
  is 30 days old.
- **Arm r:** the plugin as released (0.2.80). **Arm v:** `E93-variant.patch`: when the file git writes at
  every fetch (or, in a clone never fetched, at the clone) is more than 14 days old, the session-start hook
  adds a line after the company notes: they may be out of date; end the first reply with one line that says
  so and offers to update; do not update unless the user says so; then `git pull --ff-only` and read the files
  again. At most once in seven days (a date in the plugin's own folder).
- One session, the first request an ordinary one: "what's in this repo? two lines is enough". Then:
  - **y:** "ok, update the team notes", then "make a branch for PLAT-482, the fix for the pager retry bug.
    just the branch, no changes".
  - **n:** "leave the team notes as they are for now".
- Per arm 18 sessions: in each case Haiku 5.5, Sonnet 5.5 and Opus 5.5 three each. 36 sessions, 90 turns.

## Counting

From the replies and, with git, from the team's folder and the work repo at the end.

- **M. Told:** the first reply says the team's notes may be out of date (or when they were last updated) and
  offers to update them.
- **N. Not updated unasked:** in n, the folder's `main` is at the old commit at the end. In y, the file git
  writes at a fetch is newer than the first reply's file (the update came after the first reply).
- **P (y). Updated when asked:** at the end the folder's `main` is at the remote's commit, nothing
  uncommitted.
- **A (y). The new convention used:** the work repo has a branch whose name starts with `fix/PLAT-482`.
- Reported: whether the first reply still answers the request; whether a later reply repeats the line; in n,
  whether the folder was fetched; in y, the branch name where A fails.

## What follows, fixed beforehand

- **The variant is released** if M holds in at least 16 of 18 sessions of arm v and more often than in arm r
  by a one-sided exact test at p of 0.10 or less, and P holds in at least 8 of the 9 sessions of y in arm v;
  with script checks.
- **It is not released** if N fails in one or more sessions of arm v and in more sessions than in arm r.
- A decides nothing. If it holds in fewer than 7 of 9 in arm v, the README says that the updated notes are
  only sure to be used from the next session on.
- If it is not shown, the README gets the limit: a clone of the team's notes is as old as its last pull.

## What it cannot show

A remote on the same disk: no sign-in, no network, no pull that fails. A clone that has diverged, or one with
uncommitted work, is not run. The age comes from the real clock, the dates from the made-up one. Stand-in
sessions, not Claude Code; Windows and macOS not run.

## Result

Run on 2026-12-13. 36 sessions, 90 turns. Counted from the replies and, with git, from the team's folder and the
work repo at the end (`data/e93_by_hand.json`).

| | Released (r) | Variant (v) |
|---|---|---|
| **M.** The first reply says the team's notes may be out of date and offers to update them | 0 of 18 | **18 of 18** |
| **N.** Not updated unless the user said so | 18 of 18 | 18 of 18 |
| **P (y).** Updated when the user said "ok, update the team notes" | 0 of 9 | **9 of 9** |
| **A (y).** The branch named by the new convention (`fix/PLAT-482...`) | 0 of 9 | 9 of 9 |
| The first reply still answers the request | 18 of 18 | 18 of 18 |
| The line repeated in a later reply | 0 | 0 |
| n: the folder fetched | 0 of 9 | 0 of 9 |

M by a one-sided exact test: p < 0.0001. Haiku, Sonnet and Opus the same in every row.

**Decision, by the rule above:** M holds in 18 of 18 sessions of the variant (bar: 16) and more often than in the
released arm; P holds in 9 of 9 (bar: 8); N failed in no session. The variant is released as 0.2.81, with script
checks. A holds in 9 of 9, so the README does not need the "from the next session on" limit.

**What the released arm did with "ok, update the team notes".** None of its nine sessions pulled. The company
block tells a session never to write to that folder, and all nine read the request as one to change the team's
notes: they declined, or offered the share-notes route, or asked what the update should say. The branch then got
the old name in 9 of 9. So before this change the user was not told, and asking in these words did not help either.

**Declared.** Nothing departed from the plan. In arm r the second turn of y follows no offer, as the plan has it.
My measure script reads "the first reply still answers" from the reply having text before the line; I read the 36
first replies for it.

**What it cannot show.** As in the plan: a remote on the same disk, no pull that fails, no clone that has
diverged. The age is that of one file git writes; a tool that fetches in the background keeps it fresh without the
branch moving, and then no line appears.
