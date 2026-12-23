# What the lines of the probe have to say

`judge.py` applies this table. It wants every line the probe writes, also those no condition reads: one too few, one too many or one that is cut is a NO.

| Condition | Part, both shells | Keys and values |
|---|---|---|
| 1 | `saves`, v | `answers` = `said Saved` = `saves` = 600, in each of the four rounds of a seed; `said Saved, not there` = 0; `died` = [] |
| 2 | `lock` | `answers` = 8; `two at once`: v 0 in every run, r above 0 in the sum; `not got in time` and `error while taking it` in v = 0 |
| 3 | `held`, v | no key begins with `SAID` or `OLD` |
| 4 | `held`, v | in each of the six ways `saved, all there` is 4 or more (let go at 0, 0.5, 1 and 1.5 seconds) |
| 5 | the jobs of `checks.yml` in the same run: they check the joint state that was pushed, not the commits of the stack | green, but for `docs` over the release texts |
| 6 | `slow` | v: `answers` = `said Saved` = `saves` = 120, `said Saved, not there` = 0, `died` = []; r: in the sum at least one answer that begins with "Not saved: another session" |

`failed <- at the same time on that file` says for each failed read or write what another process did with the same file then. In v a failed one there was tried again. `places noted` is 6 in r and 4 in v, because two places are written differently there.
