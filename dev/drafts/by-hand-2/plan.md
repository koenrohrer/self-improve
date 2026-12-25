# Experiment 313: a value taken out of a note by hand leaves the use record with that turn, second attempt

Written on 2026-12-25, before its counted run. A declared second attempt of [experiment 306](../by-hand/plan.md), which holds the question, the faults found and the change in bash. Row 70 of `dev/IMPROVEMENTS.md`.

## Why again

306 left 0 of 1,530 values behind and failed condition 3: in PowerShell 7 the end of a turn in which nothing changed took 41.0 and 48.2 ms longer in two of three runs, 40 allowed. It looked at the dates of all notes files twice, and picked out the telling words anew at every turn, as 0.2.136 does.

## What is different

- `win/track.ps1`: the dates are looked at once. When no notes file changed since the record was written, and the telling words are from after it, the turn ends there. When they are older and still right, they get the time of the look.
- `probe.py` takes 41 pairs on Windows too, 15 before, because the time scatters there. Nothing else in the probe changed. The numbers of 306 are not used for this decision.
- Bash is unchanged since 306.

## Arms

r: 0.2.136, `0f8c3267`. v: `b43b291a`, the join `e7b45158` with this change (`variant.patch`). The join's other changes are judged by their own plans.

## Trial

Trial 3, seeds 3 to 5, PowerShell alone ([run](https://github.com/koenrohrer/self-improve/actions/runs/51809786670)): 0 of 612 values left in v, 414 of 612 in r. The end of a turn in which nothing changed took v 20.4 to 28.7 ms **less** than r, in both PowerShells. `dev/test_track.py` passed in both.

## Conditions, fixed before the counted run

The same as in 306. Counted seeds 3131, 3132 and 3133, none used before. Ubuntu 26.04 and macOS 15 with bash, Windows Server 2025 with Git Bash, PowerShell 5.1 and 7. In each run:

1. **Gone:** in v no file named `track.*` and no temp file beside it holds the value after that turn, in any capitals: 0 of 102. With the lock held: after the next turn.
2. **It was there:** in both arms the value was in the record before, in every case.
3. **Time:** the end of a turn in which nothing changed takes v at most 5 ms longer than r, 40 ms on Windows, median of the pairs.
4. **All jobs of the checks pass** on v, in a run started by hand. The check of `test_docs.py` that wants the number of checks in the changelog's newest entry is excepted until a release writes it. A job that fails on a time limit in code this change does not touch is started again once, and that is said.

`judge.py` judges 1 to 3. A missing or broken line is a NO. Judged once. If a condition does not hold, the change is not released.

## Known limits

As in 306: a file overwritten in place by an older copy that keeps its old date is not seen until something else in its folder changes; what the plugin itself saved also stands in `history.md` and `log.md`, which the scan names; a turn that is broken off has no end, and the next one cleans.
