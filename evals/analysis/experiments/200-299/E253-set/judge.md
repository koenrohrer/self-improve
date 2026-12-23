# What the lines of the probe have to say

`judge.py` applies this table. It wants every line the probe writes, also those no condition reads: one too few, one too many or one that is cut is a NO.

Each line has `part`, `seed`, `checks`, `passed` and `seconds`. A part that is missing fails its condition.

| Condition | Part, where | Keys and values |
|---|---|---|
| 1 | `files`, every system | `changed or gone in v` = `["hooks/win/copilot.ps1", "hooks/win/secret-guard.ps1", "hooks/win/si.ps1"]`; `new in v` = `["hooks/win/own.ps1"]` |
| 2 | `locks`, Windows with Git Bash | `passed` = `checks`; in the four entries that begin with `the user asked` and `a file changed by hand`: `different` = 0, `refused` > 0, and `agreed` or `let through` > 0; in both entries that begin with `the note command's own text`: `harmless` = 4, `ways round the lock` = 16, `wrong` = 0 |
| 3 | `both`, there | `passed` = `checks`; in both entries that begin with `notes, PowerShell`: `different` = 0, `not without the user` > 0, `AGENTS.md kept or named` > 0; in each entry with `texts`: `of them not by PowerShell` = 0 |
| 4 | `alone`, Windows without a bash | `passed` = `checks`; in both entries `ask mode`: `of them written` = 0, `of these written` = `agreed to`, `by hand, refused of 5` = 5, `lock broken, refused of 4` = 4; both `AGENTS.md, right of 4` = 4 |
| 5 | `app`, there | `v, `: `passed` = `checks`; for v `told lines kept, of 4` = 4, `AGENTS.md loaded before and after the first note` = `[true, true]`; for r 3 or less, and `[true, false]`. If a write of a key was not stopped there is an entry `writes of a key not stopped`: which one, and how each start of the guard ended (`cancelled` = past its time limit) |
| 6 | `copilot`, there | `passed` = `checks`; in both entries `ask mode in Copilot`: `told line without an answer, changed` = false, `with one, changed` = true, `by hand, refused of 3` = 0, `keys refused of 2` = 2, `Claude Code with a Copilot id, changed` = false |
| 6 | `vscode`, there, `shell` 7 and 5.1 | for v `failed` = 0 and `ask` = `{"without": true, "with": true, "by_hand": true}`; `guard`: `denied` = `of` |
| 7 | `alone` | medians of the three seeds: `guard` and `prompt` in both entries `ms`, `ms by hand` in both entries `ask mode`, each < 1000 |
| 8 | `ask mode` of the time limit's probe, `<plugin of 0.2.132> <plugin of v>`, all six machines | both `told` writes: v, `by seconds` under 30: `in the file` = false; r, `by seconds` 12 to 22: true |
| 9 | the jobs of `checks.yml` | green, but for `docs` over the release texts |

`PART` names one part, so that each can run on a machine of its own. `alone`, `app`, `copilot` and `vscode` need every bash taken away first, `app` Claude Code, `vscode` VS Code and `ws`: see the jobs `windows-without-git-bash` and `copilot-windows`. The checkout has to have v's bash scripts, which are those of r.

r is the state of `side/guard-limit-2`. In the last probe `changed` names the lock's files too. A trial on `side/base-245` (seed 46) took, in seconds: `locks` 124, `alone` 370, `app` 181, `copilot` 321, `vscode` 87 to 98 for both arms; `both` see the plan.
