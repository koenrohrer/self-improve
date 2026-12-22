# What the lines of the probe have to say

Each line has `part`, `seed`, `checks`, `passed` and `seconds`. A part that is missing fails its condition.

| Condition | Part, where | Keys and values |
|---|---|---|
| 1 | `files`, every system | `changed or gone in v` = `["hooks/hooks.json", "hooks/win/secret-guard.ps1", "hooks/win/si.ps1"]`; `new in v` = `["hooks/win/own.ps1"]`; `entries for the PowerShell tool` = `[5, 1]`; `the same command, without a filter` and `all other entries the same` are true |
| 2 | `locks`, Windows with Git Bash | `passed` = `checks`; in the four entries that begin with `the user asked` and `a file changed by hand`: `different` = 0, `refused` > 0, and `agreed` or `let through` > 0 |
| 3 | `both`, there | `passed` = `checks`; in both entries that begin with `notes, PowerShell`: `different` = 0, `not without the user` > 0, `AGENTS.md kept or named` > 0; in each entry with `texts`: `of them not by PowerShell` = 0 |
| 4 | `alone`, Windows without a bash | `passed` = `checks`; in both entries `ask mode`: `of them written` = 0, `of these written` = `agreed to`, `by hand, refused of 4` = 4, `lock broken, refused of 4` = 4; both `AGENTS.md, right of 4` = 4 |
| 5 | `app`, there | `v, `: `passed` = `checks`; for v `writes of a key stopped, of 4` = 4, `told lines kept, of 4` = 4, `AGENTS.md loaded before and after the first note` = `[true, true]`; for r 3 or less, 3 or less, and `[true, false]` |
| 6 | `alone` | in both entries `ms`, medians of the three seeds: `another command`, `guard` and `prompt` < 1000 |
| 7 | the jobs of `checks.yml` | green, but for `docs` over the release texts |

`PART` names one part, so that `both`, `locks`, `alone` and `app` can run on machines of their own. `alone` and `app` need every bash taken away first, and `app` Claude Code: see the job `windows-without-git-bash`. The checkout has to have v's bash scripts, which are those of r.
