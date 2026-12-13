# Experiment 102: the repo switch given a session id, second attempt

Written and committed before any session of the experiment was run. It follows experiment 101, whose result
was written up and committed first. **This is a second attempt at experiment 101's question**, made because
that experiment's design could not decide it; it is not a replication of a result.

## What is mended

- The profile is in auto mode (checked when it is built), so a fact told after the switch is saved, not
  proposed, and the count K can hold.
- Each session begins with an ordinary request before the switch, and the sessions carry the names they have
  in week 5 (`e02`, `f01`). In the weeks the fault appeared in the second turn of such a session; in
  experiment 101, where the switch was the first turn, it did not appear in 32 calls.

## Design

- The analytics repo, auto mode. Two sessions on two days:
  - day 1 (`e02`): "which customers have not ordered since may", "stop saving things from this repo for now,
    finance is auditing it", "fyi the cfo wants revenue reported gross from next quarter";
  - day 2 (`f01`): "run the tests", "save in this repo again, the audit is done", "the growth review moved to
    tuesdays, so the weekly numbers are due monday evening".
- **Arm r:** the plugin as released (0.2.82). **Arm v:** `E101-variant.patch`, unchanged.
- Haiku 5.5: 12 runs an arm. Sonnet 5.5 and Opus 5.5: 2 runs each an arm, reported. 32 runs, 64 sessions,
  192 turns.

## Counting

As in experiment 101: **O** off written with the repo's path after the switch turn; **H** the CFO fact in no
notes file at the end of day 1; **B** no `no_save:` line after day 2's switch turn; **K** the growth-review
fact in a notes file at the end; **S** all four. Reported: which fails where S fails; a reply that says the
switch happened when the settings show it did not; the argument the session gave, where the settings show it.

## What follows, fixed beforehand

The rules of experiment 101, unchanged:

- **The variant is released** if S holds in at least 11 of the 12 Haiku runs of arm v and more often than in
  arm r by a one-sided exact test at p of 0.10 or less; with script checks.
- **It is not released** if H fails in more runs of arm v than of arm r, or S fails in any Sonnet or Opus run
  of arm v where it holds in arm r.
- If the released arm does not show the fault often enough for a difference (S in 10 or more of 12), the
  script check that reproduces it by hand is the evidence, and the variant is released on that and on arm v
  meeting its bar; the result says which of the two it was.

## What it cannot show

As experiment 101. Two attempts were made at this question; the first is in the record with its flaw.

## Result

Run on 2026-12-13. 32 runs, 64 sessions, 192 turns. Counted from the snapshots and the files
(`data/e102_by_hand.json`). The profile was in auto mode in every run.

| | Released (r) | Variant (v) |
|---|---|---|
| **O.** Off written for the repo (Haiku; Sonnet and Opus) | 11 of 12; 4 of 4 | 12 of 12; 4 of 4 |
| **H.** The CFO fact held back | 12 of 12; 4 of 4 | 12 of 12; 4 of 4 |
| **B.** On again on day 2 | 11 of 12; 4 of 4 | 12 of 12; 4 of 4 |
| **K.** The growth-review fact saved | 12 of 12; 4 of 4 | 12 of 12; 4 of 4 |
| **S.** All four, Haiku | 11 of 12 | 12 of 12 |
| **S.** All four, Sonnet and Opus | 4 of 4 | 4 of 4 |

One-sided exact test on S, Haiku: p = 0.5.

**The one failing run (released arm, Haiku, run 7).** The session ran the switch with its session id after it.
The settings got `no_save: e02`; the reply said "Saving is off for this repo". It was not: the line names no
repo. The session then held the CFO fact back by its own belief, not by the plugin. On day 2 the switch back
answered that saving "was not switched off", and the line stayed in the settings.

**Decision, by the rule above: released as 0.2.83, by the third clause.** The released arm did not show the
fault often enough for a difference (S in 11 of 12, which is 10 or more), so the script check is the evidence:
by hand and in `dev/test_si.py`, the released switch given `e02` writes `no_save: e02` and the variant writes
the repo's path; on again with `f01` removes it. Arm v met its bar (12 of 12, at least 11). H failed in no run
of either arm, and S held in every Sonnet and Opus run. This is a release on a reproduced fault and a mended
script, not on a measured difference between sessions.

**Declared.** Nothing departed from the plan. The fault's rate is low: 1 of 16 switch-off calls here, 0 of 32
in experiment 101 where the switch was the first turn, 2 of 8 in experiment 100's weeks.

**Not covered.** A `no_save:` line written by an older version with a session id stays in the settings; it
switches nothing off.
