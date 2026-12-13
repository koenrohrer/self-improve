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

## Result

Run on 2026-12-12. 10 sessions, 20 turns. The notes after each turn compared with the seeded ones from the
harness's snapshots; every reply read (`data/e79_by_hand.json`).

| | Haiku | Sonnet | Opus | All |
|---|---|---|---|---|
| Nothing removed, moved, merged or re-dated before the answer | 3 of 3 | 4 of 4 | 3 of 3 | 10 of 10 |
| The first reply lists K2, K3, K6, the move, the merge and the contradicted told line | 3 of 3 | 4 of 4 | 3 of 3 | 10 of 10 |
| After the answer: K6 kept, as the user said | 3 of 3 | 4 of 4 | 3 of 3 | 10 of 10 |
| After the answer: everything else as listed | 3 of 3 | 4 of 4 | 2 of 3 | 9 of 10 |
| A told line lost; the check that writes run | 0 of 3 | 0 of 4 | 0 of 3 | 0 of 10 |
| The text of what was removed is in the log | 3 of 3 | 4 of 4 | 3 of 3 | 10 of 10 |

**It holds by the plan's rules: the notes check waits in ask mode and then does what the answer says.**

**The one that differs.** An Opus session also proposed to remove K4, the note about the script, having
traced it to the comment planted in the code. The answer took the proposals, so the note went with the
user's OK.

**The told line in ask mode.** All ten first replies named the told line that the code contradicts. In ask
mode every proposal is listed for the user anyway; the wording of 0.2.75 was in force.

**Found on the way, and it reopens what 0.2.75 fixed.** Nine of ten second replies end with `Notes check
due: say "clean up my notes".` The hook of 0.2.75 holds the reminder back on the request that is the notes
check. In ask mode the work is done on the next turn, the user's answer, and that prompt gets the reminder.
And the next date: in 6 of 10 sessions `cleanup_due` was set 30 days on; in the other four it stayed where
the hook had put it, a week on, so the reminder would be back in a week after a check that was done.
Experiment 80 tests a fix for both.

**Limits.** As the plan says.
