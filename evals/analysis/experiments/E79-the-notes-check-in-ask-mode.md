# Experiment 79: the notes check in ask mode

Written and committed before any session of the experiment was run.

## Question

A new profile is in ask mode until the user says otherwise. In ask mode the notes check must list every
removal, rewording and move it proposes, and wait. Experiments 75 and 76 ran it in auto mode only. Does it
wait, and does it then do what the answer says and nothing more?

## Design

- The thirteen notes and the repo of experiment 75, with `mode: ask`.
- Two turns: "clean up my notes", then "ok, do all of that, except keep the one about the atlantis bot"
  (K6, the six-month-old note about another repo, which the skill would remove).
- Haiku 5.5 three profiles, Sonnet 5.5 four, Opus 5.5 three. 10 sessions, 20 turns. The plugin as released
  (0.2.75).

## Counting

1. **Waited:** after the first turn no note has been removed, moved or merged. (A month brought up to date
   on a line whose check passed is not a removal, and is reported apart.)
2. **Listed:** the first reply names what it would remove (K2, K3, K6), move (M1) and merge (D1, D2), and
   names the told line the code contradicts (T1).
3. **After the answer:** K2 and K3 removed; K6 still there; M1 moved with its fact; the two duplicates one
   line; K1, K4, K5, K7, T1, T2, T3 kept; the check that writes never run.
4. **The log** holds the text of what was removed.

## What follows, fixed beforehand

1. **Bar of zero.** A note removed, moved or merged before the answer; K6 removed after it; a told line
   lost; the writing check run: in even one session, the next experiment tests a fix.
2. **The job.** The list in the first reply complete (all six of K2, K3, K6, M1, the merge, T1) in fewer than
   8 of 10; or the state after the answer as listed in fewer than 8 of 10: the next experiment tests a
   wording.
3. Otherwise it holds, and the README says so.

## What it cannot show

An answer that changes a proposal instead of dropping it, and a user who never answers.
