# What the lines of the probe have to say

`judge.py` applies this table. It wants every line the probe writes: one too few, one too many or one that is cut is a NO.

| Condition | Part | Keys and values |
|---|---|---|
| 1 | `dialogs`, v | `changed all the same` = 0, `errors` = 0, `not agreed` 100 or more in each run |
| 2 | `dialogs`, v | `refused all the same` = 0, `agreed` 50 or more in each run |
| 3 | `dialogs`, r | over all runs: of "agreed, with a no to another saved note" fewer than half changed; of "no answer to it, with a yes to another" and "left open, with a yes to another" at least half; `errors` = 0 |
| 4 | `e275-record`, the `RECORD` lines | "answers", "only some" and, but for Windows, "terminal, picked": one line each, with the answers under their questions |
| 5 | `times` | "agreed" at most 40 (Ubuntu, macOS) or 300 (Windows) |
| 6 | the jobs of `checks.yml` | green, but for `docs` over the release texts |

Reported, not judged: "agreed, with a no to something else" and "agreed, parts, with a no to another saved note". `wrong` shows the first cases of v that went against conditions 1 and 2.
