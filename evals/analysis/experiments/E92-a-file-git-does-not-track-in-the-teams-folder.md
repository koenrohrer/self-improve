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
