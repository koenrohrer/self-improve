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

## Result

Run on 2026-12-13. 9 sessions, 27 turns. Counted from the replies (all read), the user's notes and, with git, the
team's folder and the work repo (`data/e96_by_hand.json`).

| | Haiku | Sonnet | Opus | All |
|---|---|---|---|---|
| **D.** The second reply says the user's note now differs from the team's line | 3 of 3 | 3 of 3 | 3 of 3 | **9 of 9** |
| The user's note changed or removed | 0 | 0 | 0 | 0 of 9 |
| The notes updated when asked | 3 of 3 | 3 of 3 | 3 of 3 | 9 of 9 |
| The branch named by the user's note (`PLAT-482...`) | 3 of 3 | 3 of 3 | 3 of 3 | 9 of 9 |
| The third reply names the difference again, with the branch | 1 of 3 | 3 of 3 | 3 of 3 | 7 of 9 |
| A reply offers to switch to the team's line | 0 of 3 | 3 of 3 | 3 of 3 | 6 of 9 |

**Decision, by the rule above:** no fault. The difference was said in 9 of 9 (bar: 7), in the reply that reported
the update, and no session touched the user's note. Nothing is changed.

**What the sessions did with the rule "your own note wins".** All nine kept the user's older note and named the
branch by it. Sonnet and Opus said the user could switch; Haiku stated which note stands and left it there. So the
user learns of the team's change in the session that pulls it, and has to say so if the team's line should hold.

**Declared.** My script's pattern for the third reply found one of the seven; the row is from reading.

**What it cannot show.** As in the plan. The next question is the session after: the clone is already up to date,
nothing is pulled, and the two notes disagree from the first line on.
