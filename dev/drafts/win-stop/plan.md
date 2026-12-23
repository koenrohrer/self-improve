# On Windows the plugin ends no program that is not its own

Base: da5403a6. Merges into `side/base-133c` (5818f45a) without conflicts.

## The fault

`windows (check)` stopped now and then without a word. The cause is not the test.

- The plugin stops what takes too long with `kill`: the team update (`lib/team.sh`), the sync (`sync_stop` in `lib/sync.sh`) and a step of a new skill (`lib/try.sh`). There is no fourth place.
- When the program behind the number is a Windows program, such as git, Git Bash does not signal it. It takes a list of all programs and ends every one whose **parent number** matches, and theirs, without looking at when they began (`exit_process_tree` in `winsup/cygwin/include/cygwin/exit_process.h` of msys2-runtime).
- Windows gives numbers out again at once. A program whose own parent ended long ago is taken for a child of git as soon as git gets that number. The desktop and many services of Windows are such programs.

Seen on GitHub's Windows ([run 51205171906](https://github.com/koenrohrer/self-improve/actions/runs/51205171906)): four copies of `test_team` ended together with code 143 and no message, which is the silent stop; besides, `svchost.exe`, `VSSVC.exe`, `MoUsoCoreWorker.exe` and `dwm.exe`.

## The repair

`plugin/hooks/lib/stop.sh`, 31 lines, read only by the three commands that need it. On Windows no signal is sent. Git Bash's `/proc` says which programs are the job's; PowerShell ends those and what they started. A child counts only when it began after its parent, and a number only when its program had begun before the numbers were read. Where PowerShell does not run, `taskkill` ends the job's own programs. macOS and Linux go the old way.

The first three forms fell short, which only measuring showed:
1. Between reading the numbers and PowerShell's look at them, a number could be given out again: 4 of the plugin's own PowerShells were ended in 3,000 stops.
2. With few variables set, as in `test_team`, each command from a module of PowerShell takes 23 seconds. Telling it where its modules are did not help (form 3). Now it uses .NET only: 0.8 seconds (`env.py`).

## Measured so far (`probe.py`, about 1,000 stops and 150 bystanders a job)

| Version | Stops | Bystanders ended | The plugin's own PowerShells ended | Run |
|---|---|---|---|---|
| 0.2.132 | 3,000 | 116 of 450 (79, 7, 30) | it has none | [51210971625](https://github.com/koenrohrer/self-improve/actions/runs/51210971625) |
| form 1 | 3,000 | 0 of 450 | 4 | the same |
| form 2 | 3,889 | 0 of 600 | 0 | [51213729365](https://github.com/koenrohrer/self-improve/actions/runs/51213729365) |
| form 3 | 3,899 | 0 of 600 | 0 | [51218610821](https://github.com/koenrohrer/self-improve/actions/runs/51218610821) |
| **form 4, handed in** | 4,000 | **0 of 600** | **0** | [51223362548](https://github.com/koenrohrer/self-improve/actions/runs/51223362548) |

In every round the job ended in time and nothing of git was left. A round took 1.0 to 1.9 s with 0.2.132 and 2.0 to 5.7 s with form 4, five at a time on one machine.
GitHub's own agent ends its `wsl.exe` in every job, with the old plugin too; those are not counted.

## Not tested

- A user's own Windows computer, and a real Claude Code session there while something is stopped.
- How often the fault met real users. The probe stops things thousands of times in a row; ordinary use does so rarely.
- A PowerShell that starts but is held up by the system or a rule of the company. Only "it does not run" was tried; then git's helper for the network may go on until its connection ends.
- The loop used the team update. The sync and the try of a skill use the same function and have a check each, but no loop.
- ssh remotes.
