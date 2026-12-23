# Experiment 261: on Windows the plugin ends no program that is not its own

**Counted:** r is `ed9c2f46`, v is `689ba924` (branch `side/stack-133b`, one commit per change), run from the joint state `fc0400c1`. Paths under `dev/drafts/win-stop/` are paths there; the same files lie here in `E261-set/`, and what changes from r to v in `E261-variant.patch`. Counted side by side with the other changes of 0.2.133.

**r** is ed9c2f46, **v** is 689ba924 (`side/stack-133b`, one commit on r). Seeds 9311, 9312, 9313. All on GitHub's `windows-2025`. `run.yml` runs it, `judge.py` decides. Written before the count, on 2026-12-22.
The change was made on da5403a6 (`side/win-stop-1`) and is in the joint state `side/base-133f` (b0c52dea). On the stack it stood first as 5f6918c8 on a25fd684 (`side/stack-261`); the changed lines are the same.

## Conditions

A loop job is up to 1,000 stops of a fetch that never answers, by five workers side by side, beside 150 bystanders: programs that have nothing to do with the plugin and whose own parent has ended. One per seed with r and one with v.

1. **r shows the fault:** at least 800 stops and 150 bystanders in each job, and in all three together at least one bystander ended. Else the run shows nothing.
2. **v ends no bystander:** 0, in each job, of 150, with at least 800 stops.
3. **v ends no other program:** 0 programs ended by a signal or a kill, apart from what git's fetch and Git Bash started. Not counted: `wsl.exe`, which GitHub's own agent starts and ends, with r too.
4. **The plugin's own PowerShells:** the watcher saw one for at least 99% of the stops; none ended with anything but 0, none is left running.
5. **v really stops:** every round ended within 40 seconds, and nothing of git is left running.
6. **Time**, with all variables set and with only the few that `dev/test_team.py` hands a hook, ten times each: v stops all ten, the longest takes at most 15 seconds, and the median is at most 3 seconds over that of r on the same machine.
7. **The checks fail without it:** `test_team`, `test_try` and `test_sync` of v on the commands of r fail in exactly one line each, the one that says "without a signal".
8. **They pass with it:** the same three with v, every line.

All eight must hold. A job of r can lose its own machine to the fault it shows, and then has no line; that one job may be started again, once. A job of v may not.
The checks on macOS and Ubuntu, where nothing changes, are those of `checks.yml` on the joint commit.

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

## Seen before the plan

With an earlier form of `probe.py` (without the seed), about 1,000 stops and 150 bystanders a job, plugin on da5403a6:

| Version | Stops | Bystanders ended | The plugin's own PowerShells ended | Run |
|---|---|---|---|---|
| 0.2.132 | 3,000 | 116 of 450 (79, 7, 30) | it has none | [51210971625](https://github.com/koenrohrer/self-improve/actions/runs/51210971625) |
| form 1 | 3,000 | 0 of 450 | 4 | the same |
| form 2 | 3,889 | 0 of 600 | 0 | [51213729365](https://github.com/koenrohrer/self-improve/actions/runs/51213729365) |
| form 3 | 3,899 | 0 of 600 | 0 | [51218610821](https://github.com/koenrohrer/self-improve/actions/runs/51218610821) |
| **form 4 = v** | 4,000 | **0 of 600** | **0** | [51223362548](https://github.com/koenrohrer/self-improve/actions/runs/51223362548) |

In every round the job ended in time and nothing of git was left. A round took 1.0 to 1.9 s with 0.2.132 and 2.0 to 5.7 s with form 4, five at a time on one machine.
GitHub's own agent ends its `wsl.exe` in every job, with the old plugin too; those are not counted.
With few variables form 3 took 23 to 30 seconds for one stop, form 4 0.8. My first check for the sync passed without the repair too, because git gives up by itself there; it now sits where the sync does the stopping.

**Trial of `run.yml` and `judge.py`** with seed 9399 on a25fd684 and 5f6918c8, the stack before ([51228027689](https://github.com/koenrohrer/self-improve/actions/runs/51228027689)): all eight hold. r: 71 of 150 bystanders ended in 1,000 stops; v: 0 of 150 in 1,000, 1,000 PowerShells of its own, all ended with 0. One stop alone on a machine, median: r 0.9 s, v 1.3 s with all variables and 2.0 s with few, the longest 2.8 s. With one line taken out of a log the judge says FAILED (tried with a line of the loop, of the times and of the tests).
In the loop, five at a time, a round took 6.2 s with v and 0.9 s with r on that day's machines.

## Another fault, not the plugin's: Git Bash crashes now and then

In one check of the joint state (5818f45a with this change) a line of `test_sync` failed on Windows, "stopped in the middle at 18 places": a sync ended without a word. `faults.py` ran that section again and again and wrote down how every program ended ([51230228296](https://github.com/koenrohrer/self-improve/actions/runs/51230228296), [51235548158](https://github.com/koenrohrer/self-improve/actions/runs/51235548158)):

| | Machines | Runs of the section | Machines on which `bash.exe` crashed with 0x80000004 | Runs with a failed line |
|---|---|---|---|---|
| without the change (a25fd684) | 12 | 194 | 3 | 0 |
| with it (5f6918c8) | 4 | 52 | 1 | 1 |

- The crash is there without the change; once it hit `si.sh sync now`, the command that had failed. The one failed line in this table came on the machine with the crash. For the first one, in the joint state, no such record exists.
- The likely cause, read in the source of Git Bash and not forced: to deliver a signal it switches a program to single steps, waits 10 ms, and on a busy machine takes its handler away while the switch is still on (`interrupt_now` in `exceptions.cc`).
- Not ruled out by these counts: that the crash, or a failed line after it, is somewhat more frequent with the change. Nothing points to it: in these syncs the new code is loaded and not called.
- For users: a sync can end without a word when Git Bash crashes. The next one makes up for it once the lock it left is five minutes old.

## Not tested

- A user's own Windows computer, and a real Claude Code session there while something is stopped.
- How often the fault met real users. The probe stops things thousands of times in a row; ordinary use does so rarely.
- A PowerShell that starts but is held up by the system or a rule of the company. Only "it does not run" was tried; then git's helper for the network may go on until its connection ends.
- The loop used the team update. The sync and the try of a skill use the same function and have a check each, but no loop.
- ssh remotes.

## Result

Counted on 2026-12-22 and 2026-12-23 with the other changes of the version ([run](https://github.com/koenrohrer/self-improve/actions/runs/51245053330)), judged once with `judge.py`:

```
condition 1: yes, r: stops 1000 bystanders 150 bystanders_ended 30; stops 1000 bystanders 150 bystanders_ended 35; stops 1000 bystanders 150 bystanders_ended 33
condition 2: yes, v: stops 1000 bystanders 150 bystanders_ended 0; stops 813 bystanders 150 bystanders_ended 0; stops 1000 bystanders 150 bystanders_ended 0
condition 3: yes, v: others_ended 0 github_wsl 76; others_ended 0 github_wsl 84; others_ended 0 github_wsl 28
condition 4: yes, v: stops 1000 own_powershells 1000 own_ended_wrongly 0 own_left 0; stops 813 own_powershells 813 own_ended_wrongly 0 own_left 0; stops 1000 own_powershells 1000 own_ended_wrongly 0 own_left 0
condition 5: yes, v: rounds 1000 in_time 1000 git_left 0; rounds 813 in_time 813 git_left 0; rounds 1000 in_time 1000 git_left 0
condition 6: yes, r median 0.8, v variables all median 1.2 longest 3.3 stopped 10 | r median 0.8, v variables all median 1.2 longest 3.2 stopped 10 | r median 0.8, v variables all median 1.3 longest 1.5 stopped 10 | r median 1.0, v variables few median 2.2 longest 2.3 stopped 10 | r median 0.9, v variables few median 2.2 longest 2.7 stopped 10 | r median 1.0, v variables few median 1.8 longest 3.5 stopped 10
condition 7: yes, r: test test_team passed 63 of 64 fails ['on Windows git is stopped without a signal']; test test_try passed 128 of 129 fails ['on Windows without a signal: Git Bash hands it on to programs that are not ours']; test test_sync passed 145 of 146 fails ['on Windows it is stopped without a signal: Git Bash hands one on to programs that are not ours']
condition 8: yes, v: test test_team passed 64 of 64 fails []; test test_try passed 129 of 129 fails []; test test_sync passed 146 of 146 fails []
ALL HOLD
```

Judged after its one restarted job was in. A first verdict had been given by mistake without that job's log, because GitHub's interface answered with an error; it said NO to condition 1 for the missing job and is set aside.

Stood on experiment 259, which failed; counted again as 264.
