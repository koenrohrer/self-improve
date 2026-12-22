# Experiment 190: the saved notes in Codex and Copilot, second attempt

Written and committed before the counted run. A declared second attempt of experiment 189, whose result is written up in the same commit. No counts are
carried over: every job runs again.

## Question, change and material

As in experiment 189. Arm r is 0.2.113, arm v the same with `E190-variant.patch`. What is new against `E189-variant.patch`:
- The secret check before notes are sent no longer follows `secret_guard: off`.
- Before each delivery the guard has to refuse a made-up token. If it does not, nothing is sent. Afterwards only a guard that ran to its end and said nothing
  counts as clean.

`dev/test_si.py` has six more checks for this: the guard switched off, failing, ending without checking, broken, refusing everything, missing.
`E190-probe.py` has two more faults, so nine.

## Counting and what follows, fixed beforehand

As in experiment 189, on the same four systems, with nine faults in place of seven. **Released as 0.2.114** if all four of its conditions hold and no fault that
lets something out is known by then.

## What this cannot show

As in experiment 189. Also: a secret that the guard does not recognise is sent, as it would also have been saved.

## Result

Run on 2026-12-21 on GitHub's machines (12 jobs, run 50903090351) and on the user's Mac, after the plan was pushed
(`data/e190_notes_in_other_agents.json`).

| | Ubuntu 26.04 | Ubuntu 24.04 | macOS 15 | the user's Mac |
|---|---|---|---|---|
| `dev/test_si.py` | 977 of 977 | 977 of 977 | 970 of 970 | 970 of 970 |
| `dev/test_secret_guard.py` | 216 of 216 | 216 of 216 | 216 of 216 | 216 of 216 |
| main's `dev/test_si.py`, unchanged | 936 of 936 | 936 of 936 | 929 of 929 | 929 of 929 |
| faults noticed by the probe | 9 of 9 | 9 of 9 | 9 of 9 | 9 of 9 |

The hook's median time with 30 notes was 20 to 37 ms. All four conditions of experiment 189 hold, with nine faults in place of seven, and no
way for something to leave unchecked is known: released as 0.2.114.
