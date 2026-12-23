# What the lines of the probe have to say

`judge.py` applies this table. It wants every line the probe writes, also those no condition reads: one too few, one too many or one that is cut is a NO.

One JSON line per arm and part, with `part`, `seed`, `system`, `shell`, `arm`, `way`. A line that is missing, has `broken`, or has `asked` other than `plan` fails its condition.

| Condition | Part | Keys and values |
|---|---|---|
| 1 | `files` | `changed` = `["hooks/hooks.json", "hooks/lib/own.sh", "hooks/secret-guard.sh", "hooks/win/own.ps1", "hooks/win/secret-guard.ps1"]` |
| 2 | `quotes`, r | `told line lost` = the four ways that begin with `curly for straight` or `straight for curly` |
| 2 | `record`, r | `told line lost` = true for `Write, in another folder`, `>>`, `tee -a or Add-Content`, `cp over it`, `its name by the variable`, `python, in one call`; for `mv away, saved in the same command` on at least 3 of the 6 machines; false for `control, record untouched` |
| 3 | `quotes`, v | `told line lost` = [] and `refused` = `control, letter by letter` and the same four |
| 3 | `record`, v | `told line lost` = false for every way but `python, by a name`; `refused` = true for the seven named above and for `mv away` |
| 4 | `quotes`, v | `refused, Claude's own line` = [], and `Claude's own line changed` as in r |
| 4 | `record`, way `harmless`, v | `refused` = [] |
| 5 | `record`, `python, by a name` | reported |
| 6 | the jobs of `checks.yml` | green, but for `docs` over the release texts |

Not judged for `refused`: `Write, over it` and `Edit`. The app itself often refuses them, because the record has changed since it was read. In v the lock may be the one that refuses.
