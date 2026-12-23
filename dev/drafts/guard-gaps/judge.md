# How to judge

The probe prints one JSON line for each part and arm (`"part": "<name>, r"` and `"<name>, v"`).

| Condition in `plan.md` | Look at | Holds if |
|---|---|---|
| 1 | `scan, v`: `stopped`; `folder first, v`: `stopped` and `by kind` | at least 57; at least 60, and each kind at least 6 |
| 2 | `hex next to a word, v` and `signs nobody sees, v`: `stopped` | at least 95; at least 53 |
| 3 | every part with `refused` and `which`; `lines`: `stopped by r only`, `harmless, refused by v only`; `lines of this repo`: `only v`, `only r`; `commands`: `stopped` | v's count is not above r's for any kind; 0 and `[]`; `only v` empty outside `dev/test_*`, `only r` empty; v not below r |
| 4 | `ms of ordinary calls`: `v less r` (the median of the differences inside the pairs), median of the three seeds of a system | under 30 KB: at most 1 ms, Windows 5; the command and the file elsewhere of 30 KB: at most 5% or 1 ms, Windows 5% or 5 ms; the two notes of 30 KB: at most 10% |
| 5 | `caught` and `false alarms` of `score_creddata.py`, half by half | caught not below r's, false alarms not above |
| 6 | the jobs of the checks workflow | all pass but the count in `docs` |

`a password with signs` is reported, not judged: r and v should be the same.
