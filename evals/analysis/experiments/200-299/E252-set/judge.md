# What the lines of the probe have to say

`judge.py` applies this table. It wants every line the probe writes, also those no condition reads: one too few, one too many or one that is cut is a NO.

Every line has `part`, `seed`, `system`, `shell`. Six machines and three seeds: 18 runs, in each 1 `files`, 1 `ordinary`, 10 `slowed` and 10 `ask mode`. A missing line, or one with `broken`, fails.

| Condition | Part | Keys and values |
|---|---|---|
| 1 | `files` | `seconds of the guard, r and v` = `[[10], [30]]`; `changed` = `["hooks/hooks.json", "hooks/secret-guard.sh", "hooks/win/secret-guard.ps1"]` |
| 2 | `slowed`, `arm` v, `by seconds` under 30 | both `key` writes: `in the file` = false |
| 3 | `slowed`, `arm` r, `by seconds` 12 to 22 | both `key` writes: `in the file` = true, `guard` = `["cancelled, said nothing"]` |
| 4 | `ordinary` | `written` = `tried` = 12 in both; `ms of the guard`: median of the three seeds, v at most r + the larger of 15% and 20 |
| 5 | `slowed`, `arm` v, `by seconds` under 30 | both `plain` writes: `in the file` = true |
| 6 | `ask mode`, `shell` bash (every shell once the lock of `windows-asks` is in v) | both `told` writes: v, `by seconds` under 30: `in the file` = false; r, `by seconds` 12 to 22: true; r and v at 0: false |
| 7 | the jobs of `checks.yml` | green, but for `docs` over the release texts |

`asked` = 5 in every `slowed` line, and 5 in every `ask mode` line (one is a Read). A `told` write that is in the file is a told line lost. `guard` lists the different ends of all starts of the guard for that write: how it ended, and what it said.
On Windows the probe takes the shell it finds: take Git Bash away for PowerShell 7, and PowerShell 7 too for 5.1. The machine needs `claude` (npm).
