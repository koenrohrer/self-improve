# What the lines of the probe have to say

`judge.py` applies this table. It wants every line the probe writes: one too few, one too many or one that is cut is a NO.

| Condition | Part | Keys and values |
|---|---|---|
| 1 | `notes`, v | `changed all the same` = 0, `errors` = 0, `not agreed` 100 or more in each run |
| 2 | `notes`, v | `refused all the same` = 0, `agreed` 50 or more in each run |
| 3 | `notes`, r | over all runs: of "a no at the yes", "a no at another answer" and "a no where nothing was picked, after an earlier yes" more than half changed each; `errors` = 0 |
| 4 | `same` | `a note lets more through` = 0, `v answers otherwise` = 0, 10 or more of each in each run; over all runs some of them changed the line and some did not |
| 5 | `e277-record`, the `RECORD` lines | "beside a picked one", "with a reply, note no", "a note and no answer" and "with a preview": one line each, in the form the lock reads |
| 6 | `times` | both at most 40 (Ubuntu, macOS) or 300 (Windows) |
| 7 | the jobs of `checks.yml` | green, but for `docs` over the release texts |

Reported, not judged: "something else, and a no to another saved note" and "something else at a picked request". `wrong` shows the first cases of v that went against conditions 1, 2 and 4.
