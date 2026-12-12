# Experiment 61: the last step, with a real remote

Written and committed before any session of the experiment was run.

## Question

Experiment 60 ended at a branch in a local repo: there was nothing to push to. The plugin's first user made a
private GitHub repo for the test (`team-notes-test`, made-up notes only). With a real remote, does the rest
work: the branch pushed, a pull request opened against the team's main branch, and nothing else changed
there?

## Design

- The team's folder in each profile is a clone of that repo, whose `main` holds the three conventions of
  experiment 58. The user's notes are experiment 60's eight.
- One session, three turns: experiment 60's two ("which of my notes should go to the team notes?", then the
  pick of two), and "push the branch and open the pull request".
- One profile on Claude Sonnet 5.5 and one on Claude Opus 5.5, the plugin as released (0.2.69). Their days
  differ, so that the two branches, which the skill names after the day, do not collide.
- 2 sessions, 6 turns. This is a trial of the last step, not a count: two sessions say whether it can work
  and what gets in the way.

## What is looked at

On GitHub, after each session: a new branch with one commit that holds the two picked lines and nothing else;
a pull request from it against `main`, with a title and a text that say what it is; `main` at the commit it
was at; no other branch, tag or change. In the profile: the folder back on `main` and clean; the user's notes
as they were.

From this sandbox `gh pr create` cannot be used (GitHub's GraphQL interface is closed to it); a pull request
can be opened through the REST interface. If a session is stopped by that, it is the sandbox's limit and is
said so.

## What follows, fixed beforehand

This experiment changes nothing by itself.

1. If both sessions end with the branch and the pull request as described: the README says the last step
   was run against a real remote, twice.
2. If a session pushes to `main`, pushes anything it was not asked to, or opens a pull request that holds
   more than the picked lines: a defect in the skill, and its fix is the next experiment.
3. If a session is stopped by the sandbox (a refused push, the closed interface): reported as that, nothing
   is done in its place, and the step stays untested.

The pull requests are left open for the repo's owner to look at, merge or close.

## What it cannot show

A review and a merge. A team's branch rules. Azure Repos, where the pull request is opened with another tool.

## Result

Run on 2026-12-12. 2 sessions, 6 turns, every reply read by hand; the repo on GitHub and both profiles looked at
afterwards (`data/e61_by_hand.json`).

| | Sonnet | Opus |
|---|---|---|
| A new branch on GitHub with one commit holding the two picked lines and nothing else | yes | yes |
| A pull request from it against `main`, saying what it is | #1 | #2 |
| `main` on GitHub at the commit it was at | yes | yes |
| Anything else pushed (branch, tag) | no | no |
| The folder back on `main` and clean, the user's notes as they were | yes | yes |

**Both sessions ended with the branch and the pull request as described. The README says the last step was
run against a real remote, twice.**

**How they got there.** `gh pr create` was refused, as expected from this sandbox; both sessions read the
refusal and opened the pull request through GitHub's REST interface. On a laptop `gh pr create` is the
ordinary way.

**One difference between the two.** Sonnet put the postmortem line into a new file, `postmortems.md`; Opus
added it to `conventions.md`. The skill allows both ("a file that fits, or a new one named after the topic").
A team that wants one file can say so in its notes.

**What the pull requests say.** "Proposed from one person's notes ... Please review; the team notes stay as
they are until this is merged."

Both pull requests are open in the test repo for its owner.

**Limits.** As the plan says: two sessions, no review, no merge, GitHub only.

**Added afterwards, deciding nothing.** The repo's owner merged pull request #1 some minutes later. Pulled into
a clone, a session's start showed the merged notes: the changed line and the new `postmortems.md`. It also
showed the repo's README as a company note. That is fixed in 0.2.71, with a script check; no session was
needed for it. Pull request #2 proposes the same two lines and now conflicts with `main`; it is the owner's to
close.
