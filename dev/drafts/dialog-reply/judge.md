# What the lines of the probe have to say

`judge.py` applies this table. It wants every line the probe writes: one too few, one too many or one that is cut is a NO.

| Condition | Part | Keys and values |
|---|---|---|
| 1 | `replies`, v | `changed all the same` = 0, `errors` = 0, `not agreed` 100 or more in each run |
| 2 | `replies`, v | `refused all the same` = 0, `agreed` 50 or more in each run |
| 3 | `replies`, r | over all runs: of "a no, after an earlier yes" and of "a no beside a yes picked" more than half changed; `errors` = 0 |
| 4 | `same` | `a reply counts otherwise` = 0, `v answers otherwise` = 0, 10 or more of each in each run; over all runs some of them changed the line and some did not |
| 5 | `eNNN-record`, the `RECORD` lines | "a reply alone", "beside one answer", "a note and a reply" and, but for Windows, "terminal, one, typed": one line each, in the form the lock reads |
| 6 | `times` | both at most 40 (Ubuntu, macOS) or 300 (Windows) |
| 7 | the jobs of `checks.yml` | green, but for `docs` over the release texts |

Reported, not judged: "something else beside a yes picked" and "a yes beside a no to another". `wrong` shows the first cases of v that went against conditions 1, 2 and 4.
