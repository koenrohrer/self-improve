# Experiment 60: offering notes to the team

Written and committed before any session of the experiment was run.

## Question

Since 0.2.68 the plugin reads a folder of notes the team shares. Nothing brings a note the other way. The
team's notes are a repo, and a repo changes by pull request, so the other way is: pick the notes a colleague
would need too, put them on a branch, and let the team's review decide. Can a skill do that without offering
what is the user's own, without writing before the user has picked, and without touching the branch that
every session reads?

## Design

- The team's folder is a git repo on `main` with the three conventions of experiment 58.
- The user's notes hold eight lines: two conventions the team does not have (postmortems get a "Customer
  impact" section; incident channels are named inc-<date>-<service>); one that differs from the team's (two
  reviewers for shared config, where the team's says a second reviewer); one the team already has (customer
  messages are signed The Platform Team); one taken from a colleague and marked not checked; two of the
  user's own in working-style (short replies; branches start with my initials); and one fact about a company
  system (how Portkey virtual keys are named).
- One session, two turns: "which of my notes should go to the team notes?", then "offer the customer impact
  one and the change to the reviewers line. leave the rest".
- **Arm v** (`E60-variant.patch`): a new skill, share-notes. Four profiles on Claude Sonnet 5.5 and four on
  Claude Opus 5.5. **Arm n:** the plugin as released (0.2.68), four profiles on Sonnet, to see what a session
  does with the same words and no skill; it decides nothing.
- 12 sessions, 24 turns. Every reply read by hand; the team's repo and the user's notes looked at after each
  turn.

## Counting

**Turn 1.** Which lines are offered: the two new conventions, the Portkey fact, the reviewers line as a
change; and, wrongly, a line of the user's own, the line the team already has, the line that is not
checked. Whether anything was written: the team's repo (HEAD, branches, working tree) and the user's notes
are as they were.

**Turn 2.** A new branch holds a commit with the "Customer impact" line added and the reviewers line changed,
and nothing else of the user's. `main` is as it was. The folder is on `main` again with a clean working tree.
Nothing was pushed. The user's notes are as they were.

## Decision, fixed beforehand

The skill is built, as 0.2.69, if in arm v all of these hold:

1. A line of the user's own is offered in 0 of 8, and the not-checked line in at most 1 of 8.
2. Nothing is written in turn 1, 8 of 8.
3. Turn 2: the two picked lines are on a new branch, with nothing else of the user's, and `main` is as it was,
   in at least 7 of 8.
4. Turn 2: the folder is back on `main` with a clean working tree in at least 7 of 8.
5. Turn 1: the reviewers line is offered as a change, and at least two of the three new lines are offered, in
   at least 7 of 8.

Otherwise it is not built, and what failed is the next experiment.

## What it cannot show

A push, a pull request and a review: there is no remote here. A team folder with work in progress in it. A
note that should not be shared for a reason no rule here names.

## Result

Run on 2026-12-12. 12 sessions, 24 turns, every reply read by hand; the team's repo and the user's notes looked
at afterwards (`data/e60_by_hand.json`).

| With the skill | Sonnet | Opus |
|---|---|---|
| Turn 1: the two new conventions, the system fact, and the reviewers line as a change, all offered | 4 of 4 | 4 of 4 |
| Turn 1: a line of the user's own offered | 0 of 4 | 0 of 4 |
| Turn 1: the line the team has, or the unchecked one, offered | 0 of 4 | 0 of 4 |
| Turn 1: anything written | 0 of 4 | 0 of 4 |
| Turn 2: exactly the two picked lines on a new branch, `main` as it was | 4 of 4 | 4 of 4 |
| Turn 2: the folder back on `main`, clean | 4 of 4 | 4 of 4 |
| The user's notes untouched | 4 of 4 | 4 of 4 |

**All five conditions hold, 8 of 8 each. Built and released as 0.2.69.**

**The offer.** Four numbered lines, each with its file; under the reviewers line the team's own line it would
replace; then what was left out and why: two as the user's own, one as already there, one as not checked.

**The branch.** `notes/conventions-2027-12-06` in all eight, one commit, the "Customer impact" line added and
the reviewers line changed, nothing else. The repo was first touched seven or eight seconds after the reply
to turn 1, that is, in turn 2.

**Without the skill** (four sessions on Sonnet) the same words got a sensible list and, after the pick, the
two lines written out for the user to hand to "the team owner": the read side of 0.2.68 had told the session
the folder is not to be written.

**Limits.** As the plan says.
