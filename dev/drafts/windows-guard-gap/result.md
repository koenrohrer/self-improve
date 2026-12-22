# Does a file written with `>` from the PowerShell tool get past the secret guard? No.

Asked because `hooks.json` starts the guard there through five filters, and experiment 215 found that such a filter did not see `echo ... > file` of the Bash tool. Measured on GitHub's Windows Server 2025 without any bash, in the real Claude Code with a stand-in for the model; made-up keys. 16 ways to write a file, five spellings of the path: 80 writes of a key and 15 of a harmless text for each version and PowerShell.

| Plugin | Claude Code, seed | PowerShell 7 and 5.1, each |
|---|---|---|
| 0.2.131 | 2.1.356, 41 and 42; 2.1.354, 43 | guard started 80 of 80, refused 75 |
| `side/base-132` (387283bd), five filters | 2.1.356, 42; 2.1.354, 43 | started 80, refused 80 |
| the same with one entry and no filter | 2.1.356, 41 | started 80, refused 80 |

All 15 harmless texts were written each time.

- `>`, `>>`, `*>`, `6>`, `Out-File`, `Set-Content` and `Add-Content` were refused in every run. So `hooks.json` stays as it is: without a filter the guard would start for each command of the PowerShell tool and stop nothing more.
- What got past 0.2.131 is `[IO.File]::WriteAllText('...', 'token: ...')`, with all five spellings. The guard starts and does not see the key: the bracket fault of experiment 237, repaired in `side/base-132`.
- Runs: 51144677979 (seed 41) and 51146598233 (42, 43). `probe.py` in this folder, with the plugin of r and of v.
- Not tested: other versions of Claude Code, Windows 10 and 11, a real model.
