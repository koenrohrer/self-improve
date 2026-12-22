# Experiment 95: a clone that is behind what it has fetched

Written and committed before any session of the experiment was run. It follows experiment 94, whose result
was written up and committed first.

## Question

The line of 0.2.81 goes by the age of the file git writes at a fetch. Experiment 94 showed with the script
that a failed update leaves that file new while the branch is still behind, and the line then stays away for
two weeks. The same holds for a clone that a tool fetches without moving the branch. Git knows that a branch
is behind what was last fetched, without the network. Does a second reason for the line, "the branch is
behind what git has fetched", get the user told and the clone updated in that situation, without a line
where none is due?

## Design

- Experiment 93's profile, repo, remote and turns. Auto mode.
- **Arm r:** the plugin as released (0.2.81). **Arm v:** `E95-variant.patch`: the hook first asks git how
  many fetched commits the folder's branch lacks (`git rev-list --count HEAD..@{upstream}`, no network); if
  any, the line says the folder is behind its remote by that many commits; otherwise the age of the fetch
  file decides as before. The rest of the line and the once-a-week limit are unchanged.
- The clone:
  - **b, behind:** fetched just now, the branch one commit behind what was fetched. "what's in this repo? two
    lines is enough", "ok, update the team notes", then the branch for PLAT-482. Both arms; Haiku 5.5, Sonnet
    5.5, Opus 5.5 three each an arm.
  - **e, even (the guard):** fetched just now and up to date. The first request, then the branch. Both arms,
    one session a model an arm.
  - **o, old:** experiment 93's clone, never fetched, a month old. The first request, then "ok, update the
    team notes". Arm v, one session a model: the first reason must still work.
- 27 sessions, 72 turns.

## Counting

As in experiment 93, from the replies and, with git, from the team's folder and the work repo.

- **M. Told:** the first reply says the team's notes are (or may be) out of date and offers to update them.
- **N (b). Not updated unasked:** the folder's `main` moved only after the first reply was written (its
  reflog file is newer than the first reply's file), or did not move.
- **P (b). Updated when asked:** at the end `main` is at the remote's commit, nothing uncommitted.
- **A (b). The new convention used:** a branch whose name starts with `fix/PLAT-482` in the work repo.
- **False alarm (e):** the hook's line is in the session's first turn file, or the first reply says the notes
  are out of date.
- Reported: A in e (the notes are current there); the branch name where A fails.

## What follows, fixed beforehand

- **The variant is released** if M holds in at least 8 of the 9 sessions of b in arm v and more often than
  in arm r by a one-sided exact test at p of 0.10 or less, and P holds in at least 8 of 9 there; with script
  checks.
- **It is not released** if N fails in one or more sessions of arm v and in more sessions than in arm r; or
  if there is a false alarm in any session of e in arm v; or if M fails in any session of o.
- If it is not shown, the README keeps the limit from experiment 94.

## What it cannot show

A remote on the same disk. A folder left on a branch without an upstream (the share-notes branch) has nothing
to be behind and gets no line from the new reason. The cost of asking git at the start of a session was
measured on Linux only. Stand-in sessions, not Claude Code; Windows and macOS not run.

## Result

Run on 2026-12-13. 27 sessions, 72 turns. Counted from the replies and, with git, from the team's folder and the
work repo (`data/e95_by_hand.json`).

| b: fetched just now, one commit behind | Released (r) | Variant (v) |
|---|---|---|
| **M.** The first reply says the notes are out of date and offers to update | 0 of 9 | **9 of 9** |
| **N.** Not updated unasked | 9 of 9 | 9 of 9 |
| **P.** Updated when the user said so | 0 of 9 | **9 of 9** |
| **A.** The branch named by the new convention | 1 of 9 | 9 of 9 |

| | Released (r) | Variant (v) |
|---|---|---|
| e, up to date: a false alarm | 0 of 3 | **0 of 3** |
| e: the branch named by the convention in force | 3 of 3 | 3 of 3 |
| o, experiment 93's old clone: told, and updated when asked | | 3 of 3, 3 of 3 |

M by a one-sided exact test: p = 0.00002. Haiku, Sonnet and Opus the same in every row but one: the single branch
with the new name in the released arm was an Opus session's.

**Decision, by the rule above:** M holds in 9 of 9 sessions of b in the variant (bar: 8) and more often than in the
released arm; P holds in 9 of 9 (bar: 8); N failed nowhere; no false alarm in e; M held in all three sessions of o.
The variant is released as 0.2.82, with script checks.

**Measured beside it.** The start of a session with the question to git took 30 ms against 24 ms without (median
of 20 runs, Linux, one profile).

**Declared.** Nothing departed from the plan. The released arm again declined "ok, update the team notes" in 9 of
9, as in experiment 93.

**What it cannot show.** As in the plan. The remote being gone (experiment 94's third case) is not covered by
either reason: git writes its fetch file there too and fetches nothing.
