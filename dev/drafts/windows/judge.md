# What the lines of the probe have to say

Each line has `part`, `seed` and `seconds` (since the start of the probe). A part that is missing fails its condition.

| Condition | Part, where | Keys and values |
|---|---|---|
| 1 | `files`, every system with a bash | `changed or gone in v` is `["hooks/hooks.json", "skills/doctor/SKILL.md"]`; `new in v` is the three names in `hooks/win/`: `find-secret.ps1`, `secret-guard.ps1`, `si.ps1`; `hooks of r` = `hooks of v` = `hooks that begin with the whole hook of r`. Version numbers in the files are left out of the comparison |
| 1 | `shells`, there, twice (`LANG` is `C` and `en_US.UTF-8`) | `passed` = `of`, and `of` > 0 |
| 2 | `ms`, there | for `prompt`, `rules` and `guard`: `v` - `r` <= 5; on Windows <= 10 |
| 3 | `both`, Windows with Git Bash | in each entry with `texts`: `of them not by PowerShell` = 0, and in the made-up lines and the long texts `refused by bash` >= 87 and >= 20, which is what is put into them; in each entry that ends in `, by PowerShell only`: `no known reason` = 0 |
| 3, 4 | `both` | `passed` = `checks` |
| 4 | `both` | in both entries that begin with `notes, PowerShell`: `different` = 0, `steps` >= 96, and `add`, `replace`, `remove`, `found`, `secret`, `undo` and `history` >= 12 each |
| 5 | `alone`, Windows without a bash | `passed` = `checks`, and `checks` > 500 |
| 5 | `app`, there | `v, `: `passed` = `checks` = 22; `v, PowerShell 7: writes of a key stopped, of 3` and the one with 5.1 = 3; the same two for `r` = 0. The `passed` beside `checks` = 45 counts r too and says nothing |
| 6 | `alone` | in `PowerShell 7: the check broken` and the one with 5.1: `ways` = 6, `saves tried` = `refused` = 24, `saved` = 0, `saved with the guard switched off` = 6 |
| 7 | `alone` | in `PowerShell 7: ms` and `PowerShell 5.1: ms`: `guard` < 1000 and `prompt` < 1000 |
| 8 | the jobs of `checks.yml` | green, but for `docs` over the changelog's count |

Which parts run depends on the machine. With a bash: `files`, `shells`, `ms`, on Windows also `both`. Windows without one: `alone` and `app`. How to take every bash away and install Claude Code on GitHub's machine: the job `windows-without-git-bash` in `tests.patch`. `N` and `SEQ` are set in the probe; give it `SEED` only. The longest run so far took 8 minutes and 53 seconds, on a slow machine.

Start it with `python3 -I` from the top of a checkout in which `tests.patch` is applied: it takes `test_hook_text.py`, `test_windows.py` and `test_windows_app.py` from `dev/`, and the plugin from its two arguments. The bash guard of `both` is the one of the checkout, so that has to be v as well.
