# What the lines of the probe have to say

Each line has `part`, `seed`, `checks`, `passed` and `seconds`. A part that is missing fails its condition.

| Condition | Part, where | Keys and values |
|---|---|---|
| 1 | `files`, every system | `changed or gone in v` = `["hooks/win/secret-guard.ps1", "hooks/win/si.ps1"]`; `new in v` = `["hooks/win/own.ps1"]` |
| 2 | `locks`, Windows with Git Bash | `passed` = `checks`; in the four entries that begin with `the user asked` and `a file changed by hand`: `different` = 0, `refused` > 0, and `agreed` or `let through` > 0; in both entries that begin with `the note command's own text`: `harmless` = 4, `ways round the lock` = 16, `wrong` = 0 |
| 3 | `both`, there | `passed` = `checks`; in both entries that begin with `notes, PowerShell`: `different` = 0, `not without the user` > 0, `AGENTS.md kept or named` > 0; in each entry with `texts`: `of them not by PowerShell` = 0 |
| 4 | `alone`, Windows without a bash | `passed` = `checks`; in both entries `ask mode`: `of them written` = 0, `of these written` = `agreed to`, `by hand, refused of 5` = 5, `lock broken, refused of 4` = 4; both `AGENTS.md, right of 4` = 4 |
| 5 | `app`, there | `v, `: `passed` = `checks`; for v `told lines kept, of 4` = 4, `AGENTS.md loaded before and after the first note` = `[true, true]`; for r 3 or less, and `[true, false]` |
| 6 | `alone` | medians of the three seeds: `guard` and `prompt` in both entries `ms`, `ms by hand` in both entries `ask mode`, each < 1000 |
| 7 | the jobs of `checks.yml` | green, but for `docs` over the release texts |

`PART` names one part, so that `both`, `locks`, `alone` and `app` can run on machines of their own. `alone` and `app` need every bash taken away first, and `app` Claude Code: see the job `windows-without-git-bash`. The checkout has to have v's bash scripts, which are those of r.

r is the state with experiment 239 (made against c7c0ebf8). If its bash lock changes after that, run `locks` once before the counted run: v has to follow. With seed 44 the parts took 274 s (`alone`), 102 (`locks`), 184 (`app`) and 449 (`both`), each on a machine of its own.
