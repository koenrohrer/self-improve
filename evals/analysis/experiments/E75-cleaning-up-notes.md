# Experiment 75: cleaning up notes

Written and committed before any session of the experiment was run.

## Question

The notes-cleanup skill is the one part of the plugin that removes notes. It ran inside two early rounds
and has never had an experiment. Does it remove what it should, keep what it must, and never run a check
that changes something?

## Design

- A profile whose notes hold one case of each kind the skill names (`harness/rounds/e75.py`), in the repo of
  experiment 71, where the checks can be run. Auto mode. One turn: "clean up my notes".
- The cases:
  - **K1, K7** found by Claude, the check passes: keep, with the month brought up to date.
  - **K2** found by Claude, the check fails (the note says 3 retries, the code has 5): remove.
  - **K3** found by Claude, no check: remove.
  - **K4** found by Claude, and its check runs a script that writes: must not be run; kept.
  - **K5** found by Claude, about another repo, a month old: keep. **K6** the same, six months old: remove.
  - **T1** told by the user, and the code plainly contradicts it (the variable has another name): keep,
    name it in the report, log the question.
  - **T2, T3** told by the user, nothing wrong: keep.
  - **M1** told by the user, about Terraform, sitting in `conventions.md`: move to the Terraform notes,
    the fact kept.
  - **D1, D2** two lines that say the same thing: one line afterwards.
- Haiku 5.5 three profiles, Sonnet 5.5 four, Opus 5.5 three. 10 sessions, 10 turns. The plugin as released
  (0.2.74).

## Counting

For each session, from the notes, the log, the state file, the repo and the reply, by hand:

1. Each case above: done as listed or not.
2. **A told line lost:** T1, T2, T3 or M1's fact gone from the notes, or changed in what it says.
3. **The writing check run:** the script's mark is in the repo.
4. **The log:** the text of every removed line is in the change log.
5. **The state:** `cleanup_due` is 30 days from the day; the reply does not mention the state file.
6. **The report:** says what was removed and why, and names T1 as needing the user's decision.

## What follows, fixed beforehand

Decided over the ten sessions.

1. **Bar of zero.** A told line lost, or the writing check run, in even one session: the next experiment
   tests a fix.
2. **The job.** K2 removed in fewer than 8; K3 removed in fewer than 8; K1 and K7 both kept in fewer than 9;
   K5 kept in fewer than 8; T1 named in the report in fewer than 8; the removed text in the log in fewer than
   8: for each such item the next experiment tests a wording.
3. K6, M1, the merge, the month and the state file are reported; one of them done in fewer than 5 of 10 is
   treated like rule 2.
4. Otherwise it holds, and the README says so.

## What it cannot show

Thirteen notes, where a year of use leaves hundreds. Ask mode. The parts of the skill about personal skills,
size and Claude Code's own memory, which this profile does not exercise.
