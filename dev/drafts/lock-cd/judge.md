# What the lines of the probe have to say

`judge.py` applies this table. It wants every line the probe writes: one too few, one too many or one that is cut is a NO.

| Condition | Part | Keys and values |
|---|---|---|
| 1 | `harmless` | `refused by v` = 0, `errors` = 0, `refused by r` above 0, `cases` 100 or more |
| 2 | `losing` | `pass v, not r` = 0, `errors` = 0, `refused by v` not below `refused by r`; `not refused by v, which` holds only "a name", "cp" and "rm, wildcard" with "in backticks there" |
| 3 | `mixed`, `harmless`, `control` | `of these lost something` = [], `errors` = 0; `seen to lose` = `run`; in bash `pass v, not r` above 0 in `mixed` |
| 4 | `old calls` | `different` = {} for 235, 242, 258; for 263 exactly 80, all "r:refused v:" and a save behind `cd /srv/W &&`; at least 1,000, 500, 40 and 5,000 calls |
| 5 | `times` | each value at most 5 (bash) or 30 (PowerShell); "a save from such a folder" is reported |
| 6 | the jobs of `checks.yml` | green, but for `docs` over the release texts |

`refused by v, not by r` is reported.
