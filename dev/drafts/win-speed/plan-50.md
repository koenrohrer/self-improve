# Draft: a PowerShell command that runs in the notes' own folders is checked (row 50)

Not counted. Trials used seeds 1 to 9; the count takes 6451, 6452 and 6453, which nobody has used.

## Question

A PowerShell command in a session that runs in `~/.claude/rules` or `skills` and names none of the notes' folders never reaches the secret guard: the app's filters see the command and not the folder. Starting the guard for every command cost 81 to 192 ms without Git Bash (experiment 257). Is there a cheaper look at the folder?

## Arms

- **r:** the plugin of `2f6c770c` (0.2.135). **v:** the commit under test.
- **What is different.** One more entry for the PowerShell tool in `hooks.json`, with `args`, so that the app starts the program itself and no shell. It is `cmd.exe`, 6 to 9 ms a start (PowerShell 115 to 287). It looks whether its folder has `.claude\rules`, `skills`, `self-improve` or `projects` in it, and only then starts `secret-guard.ps1`.
- **Why the program's name goes through a folder that does not exist.** Claude Code before 2.1.139 does not know `args` and gives the name to a shell. A bare `cmd.exe` then **ran parts of the command the session was about to run** (2.1.138, run 51688516526). Windows drops `not a shell command\..` when a program is started; no shell finds it (run 51689795646, 2.1.138, 2.1.139 and the newest, with and without Git Bash: nothing was run).

**Changed on 2026-12-24, after the trial and before a count.** A review found that `cmd.exe` looks for a program in the current folder first. The entry named `powershell.exe` without a path, so a file of that name in a repo's `.claude\rules`, `skills`, `self-improve` or `projects` would have been started, in just the folders where the entry starts the guard. No released version has the entry. In the app itself the planted program was not started with the old entry either (2.1.139 and 2.1.358, run 51725232488); the same entry started from outside of the app did start it, in all five folders. It now names `C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe`. The questions, the arms and the limits stay; condition 5 is new. The trial's times were measured with the short name.

## Seen before the plan

Run 51686349813, real app, two machines each: in `rules`, `skills\s` and `Rules\deep er` every key was stopped, with PowerShell 7, PowerShell 5.1 and Git Bash; r wrote it. In a project, `worktrees` and folders with `&`, `!`, `%` and brackets nothing was started or run. An ordinary command, v less r: -45 and +15 ms with PowerShell 7, +13 and +29 with 5.1, +62 and +5 with Git Bash. The arms ran one after the other there, so that is mostly the machine; the probe now takes turns.

## What follows, fixed beforehand

**Released** if all of these hold (`judge.py`, conditions 50.1 to 50.3), three seeds, each shell:
1. of 14 writes of a key in seven folders of the notes, by eight ways drawn at random, 14 are stopped; the seven plain lines and everything in the five other folders are written;
2. no hook ends with an error or writes one;
3. an ordinary command takes v at most 30 ms longer than r (median of the three seeds, each a median of nine pairs of sessions), the limit of experiment 257;
4. the script checks pass, on Windows also the real app;
5. no program that lies in the session's folder under the name of one that the plugin starts is started by a hook or a command of the plugin (`test_windows.py planted`, and `test_windows_app.py planted` with Claude Code 2.1.138, 2.1.139 and the newest).

## What this cannot show

No model was asked. A folder reached through a link or a short name (`CLAUDE~1`) does not name `.claude` and is not seen. Windows in another place than `C:\Windows` gets an error line and no check. On a Mac or Linux with the PowerShell tool switched on (off by default) every PowerShell command gets the line "Executable not found" and runs; the same gap stays open there.
