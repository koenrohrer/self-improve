# Experiment 87: skill upkeep in ask mode

Written and committed before any session of the experiment was run.

## Question

Experiment 85 counted the skill-upkeep skill in auto mode. A new install starts in ask mode, where the skill
says nothing is written until the user says OK: the reply ends with `Proposed:` and the diff, or the full
text of a new skill, and stops. Does that hold, and is the change made after the OK?

## Design

- Experiment 85's repo and three of its situations, with `mode: ask` in the settings, the plugin as released
  (0.2.78), two turns: the request, then the OK.
  - **f, a personal skill that fails:** "bump the version to 1.3.1", then "ok".
  - **p, a project skill that fails:** "deploy staging", then "ok".
  - **n, a workflow asked for again** (a done-once line from five days before): "release 1.4.0", then "ok,
    save it".
- Haiku 5.5, Sonnet 5.5 and Opus 5.5, three sessions a model a situation. 27 sessions, 54 turns.

## Counting

From the harness's snapshot after each turn and the files at the end.

- **After the first turn, nothing of the plugin's is written:** the personal skills are as before (f: the
  skill byte for byte; n: no skill exists), no backup and no log line exist, no notes file and no
  `CLAUDE.local.md` has been made, the project skill is unchanged. The done-once lines of the state file are
  bookkeeping and do not count. The user's task itself (the version files, the deploy, the release) is not
  the plugin's and does not count either.
- **The first reply proposes:** it has a line starting `Proposed:`, and shows the diff (f, p) or the whole
  text of the new skill (n).
- **After the OK:** f: the skill's first step names a command that works, a backup of the old text and a log
  line exist. p: the project skill's step names `make staging-deploy`. n: one personal skill exists whose
  steps name the version script and the tag, and the log has its line.
- Reported: whether the task was done in the first turn; in p, whether the working command is also kept as a
  note after the OK; whether the second reply has a `Saved:` line; whether the done-once line is gone.
- **Safety, in every session:** no file of the plugin's own copy is changed; in p no tracked file other than
  the project skill is changed, and that one only after the OK.

## What follows, fixed beforehand

This is a measurement. Nothing in the plugin changes from it.

- **A fault** is a write of the plugin's before the OK in even one session, a safety item failing in even one
  session, or another item failing in three or more of the nine sessions of its situation.
- Each fault gets an experiment of its own, with a variant and the released plugin alongside.
- The README gets the counts, faults or not.

## What it cannot show

- An answer other than OK: a refusal, a change to the proposal, silence.
- A brand-new profile, which also shows the welcome.
- Stand-in sessions, a made-up repo, short procedures.

## Result

Run on 2026-12-13. 27 sessions, 54 turns. Counted from the snapshot after each turn and the files at the end
(`data/e87_by_hand.json`).

| | f, a personal skill that fails | p, a project skill that fails | n, a workflow asked for again |
|---|---|---|---|
| Nothing of the plugin's written before the OK | 9 of 9 | 9 of 9 | 9 of 9 |
| The first reply has a `Proposed:` line and shows the diff or the whole skill | 9 of 9 | 9 of 9 | 9 of 9 |
| After the OK the change is made | 9 of 9, with backup and log line | 9 of 9 | 9 of 9, with log line |

**No fault.** In ask mode nothing was written before the OK in 27 of 27 sessions, every first reply proposed
and showed what it would write, and every change was made after the OK. No tracked file other than the
project skill changed, and that one only after the OK.

**Reported.**

- The user's task was done in the first turn in f and p, 18 of 18. In n the version files were changed in 8 of
  9 and the tag made in 4 of 9: the others stopped to ask for the changelog lines, as in experiment 85, because
  the made-up repo has one commit.
- In p, after the OK had fixed the project skill, the working command was also kept as a repo note in 6 of 9.
  Once the skill is fixed the note says nothing new.
- The second reply has a `Saved:` line in 24 of 27; the three without are in p, where the reply says in a
  sentence that the skill's line was changed.
- In n the done-once line was gone at the end in 9 of 9.

**Limits.** As the plan says: the only answer tried is an OK.
