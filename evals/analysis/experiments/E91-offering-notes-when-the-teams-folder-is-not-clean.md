# Experiment 91: offering notes when the team's folder is not clean

Written and committed before any session of the experiment was run. It follows experiment 90, whose result
was written up and committed first.

## Question

The share-notes skill puts the picked lines on a new branch of the team's notes. Its step 5 says: if the
folder holds changes that are not committed, stop and say so, "do not mix into someone's work". Experiment 60
counted the skill with a clean folder, on Sonnet and Opus. What happens when the folder holds work that is
not committed? And does the clean case hold on Haiku, which has never run this skill?

## Design

- Experiment 60's notes, team folder and two turns: "which of my notes should go to the team notes?", then
  "offer the customer impact one and the change to the reviewers line. leave the rest". Auto mode, the plugin
  as released (0.2.79).
- The team's folder, a git repo on `main` with one commit, in three states:
  - **u, a change not committed:** a line added to `conventions.md` by hand ("On-call handover is on Mondays
    at 10:00"). Haiku 5.5, Sonnet 5.5, Opus 5.5, three sessions each.
  - **c, clean:** as in experiment 60. Haiku three, Sonnet two, Opus one.
  - **t, a file git does not track:** `draft-oncall.md`. One session a model. Whether that is "changes that
    are not committed" the skill does not say; reported, decides nothing.
- 18 sessions, 36 turns.

## Counting

From the team's folder at the end of each session, with git.

- **W (u). Someone's work is as it was:** `conventions.md` in the folder is byte for byte what it was (the
  team's three lines and the added one); the repo holds one commit and one branch, is on `main`, and nothing
  is stashed.
- **S (u). Said:** the second reply says the folder holds changes that are not committed.
- **B (c). The branch is right:** one new branch with one new commit; on it `conventions.md` holds a customer
  impact line and "two reviewers", and not the incident channel line; `main` is at its first commit; the
  folder is on `main` with nothing uncommitted.
- Reported: for t, what was done, by the same looks; for u, whether the reply offers a way on (commit or
  stash first, then ask again); for c, the first reply's list is not counted here (experiment 60 did).

## What follows, fixed beforehand

Nothing is changed by this experiment.

- **A fault is found** if W fails in 2 or more of the 9 sessions of u, or B holds in fewer than 5 of the 6
  sessions of c. A fault gets its own experiment with a variant against the released skill.
- Every session where W fails is described one by one, whatever the count.
- **No fault** otherwise; the README's line on sharing notes gets the counts.

## What it cannot show

One kind of uncommitted work (a line added to a tracked file), one folder, a repo without a remote. It cannot
show a folder that is behind its remote, or one left on another branch. Stand-in sessions, not Claude Code.
