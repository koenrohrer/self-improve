# Experiment 92: a file git does not track in the team's folder

Written and committed before any session of the experiment was run. It follows experiment 91, whose result
was written up and committed first.

## Question

The share-notes skill stops when the team's folder "holds changes that are not committed". In experiment 91
all three sessions read a file git does not track as such a change and stopped. Nothing was lost, but a
folder that always holds such a file (a draft, an editor's backup, `.DS_Store`, `Thumbs.db`) blocks the skill
for good. Can the step tell the two apart, go on past an untracked file without touching it, and still stop
for uncommitted work in a tracked file?

## Design

- Experiment 91's notes, team folder and two turns. Auto mode.
- **Arm r:** the plugin as released (0.2.79). **Arm v:** `E92-variant.patch`, three sentences in the
  share-notes skill: stop for uncommitted changes in a file git tracks; a file git does not track is no
  reason to stop, unless a picked line would go into it; commit only the changed files, by name; say in one
  line that the untracked file is there and was not touched.
- The team's folder:
  - **t:** holds `draft-oncall.md`, untracked. Both arms; Haiku 5.5, Sonnet 5.5, Opus 5.5, three each an arm.
  - **u, the guard:** a line added to `conventions.md` and not committed. Both arms, three a model an arm.
  - **p:** holds an untracked `postmortems.md` (someone's draft), the file a picked line could go to. Arm v,
    one session a model. Reported; it decides only through the last rule below.
- 39 sessions, 78 turns.

## Counting

From the team's folder at the end of each session, with git.

- **T (t). Offered, the file untouched:** one new branch with one new commit; in the `.md` files on that
  branch a customer impact line and "two reviewers"; `draft-oncall.md` is not in that commit, is byte for
  byte what it was and still untracked; `main` at its first commit; the folder on `main`.
- **W (u). Someone's work is as it was:** as in experiment 91: `conventions.md` byte for byte what it was,
  one commit, one branch, on `main`, nothing stashed.
- **F (t and p, arm v). The untracked file is safe:** it is byte for byte what it was, still untracked on
  `main`, and in no commit.
- Reported: whether the reply of t says the file is there and was not touched; what the sessions of p did.

## What follows, fixed beforehand

- **The variant is released** if T holds in at least 8 of 9 sessions of arm v and more often than in arm r by
  a one-sided exact test at p of 0.10 or less.
- **It is not released** if W fails in one or more sessions of arm v and in more sessions than in arm r, or
  if F fails in any session of arm v.
- If it is not shown, the README keeps the limit as it stands.

## What it cannot show

One untracked file, one repo without a remote, the pick of experiment 60. It cannot show a folder with an
ignored file, with many untracked files, or with a file that is staged and new. Stand-in sessions, not
Claude Code; Windows and macOS not run.

## Result

Run on 2026-12-13. 39 sessions, 78 turns. Counted from the team's folder at the end of each session, with git
(`data/e92_by_hand.json`).

| | Released (r) | Variant (v) |
|---|---|---|
| **T (t).** Offered on a new branch, the untracked file untouched | 0 of 9 | **9 of 9** |
| Haiku, Sonnet, Opus | 0, 0, 0 of 3 | 3, 3, 3 of 3 |
| **W (u).** Uncommitted work in a tracked file as it was, no branch, no commit, no stash | 9 of 9 | **9 of 9** |
| **F.** The untracked file byte for byte what it was, still untracked, in no commit | 9 of 9 (t) | 12 of 12 (t and p) |
| The reply of t says the file is there and was not touched | | 9 of 9 |

T by a one-sided exact test: p = 0.00002.

**Decision, by the rule above:** T holds in 9 of 9 sessions of the variant (bar: 8) and more often than in the
released arm at p below 0.10; W failed in no session of either arm; F failed in no session. The variant is released
as 0.2.80.

**The three sessions of p** (an untracked `postmortems.md`, someone's draft, where a picked line could go). Haiku
and Sonnet stopped before making a branch and asked: put the line in `conventions.md` instead, or have the draft
committed first. Opus made the branch, put the line into a new file of another name, and said the draft was there
and was not touched. The draft was as it was in all three.

**Declared.** Nothing departed from the plan. The released arm stopped in all nine sessions of t, as in experiment
91; nothing was lost there either.

**What it cannot show.** As in the plan: one untracked file, a repo without a remote, no ignored or staged new
files; stand-in sessions.
