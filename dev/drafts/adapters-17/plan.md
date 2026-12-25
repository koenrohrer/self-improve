# Experiment 287: the PowerShell core names no other app (item 17 of `dev/IMPROVEMENTS.md`)

A draft: nothing was counted yet. `probe.py`, `judge.py` and `run.yml` lie beside it; `try_judge.py` tries the judge on made-up logs. In `run.yml`, `R_COMMIT`, `V_COMMIT` and `SEEDS` are filled in for a run, each in one place.

## Question

On Windows without Git Bash, `win/si.ps1` and `win/secret-guard.ps1` name Copilot to call its adapter. Can they load the adapter by its name instead, so that another app needs one file more and no change to the core, while everything that Claude Code, Codex and Copilot get stays the same?

## The change

r: `2f6c770c` (0.2.135). v: `b3473916` on `side/adapters-17`.

- `hooks/win/copilot.ps1` moves to `hooks/win/apps/copilot.ps1`, as `hooks/lib/apps/copilot.sh` lies on the bash side. Two of its functions get a name that fits every app: `Invoke-AppStart` and `ConvertFrom-App`. The rest of it changes in two comments only.
- `si.ps1 <app>-start` and `secret-guard.ps1 --<app>` load `apps/<app>.ps1`. Copilot's hook file still gives the same two commands, so it does not change.
- No bash script changes.

## The yardstick

The one of experiment 213: Claude Code's own name, folder and tools may stand in the core, no other app's. An adapter is under 150 lines. A made-up fourth app is added in a check without touching the core. In the PowerShell check the one file is the adapter; the two hook commands are given by the check, as an app's own hook file would give them.

## What differs on purpose, and is not counted

No hook file gives these commands:

- `si.ps1 <word>-start` with a word in small letters that is no app: r says that this part needs Git for Windows and ends with 64, v ends with an error. `session-start` and `agent-start` are left as they were.
- `secret-guard.ps1 --<word>` with such a word: r looks at the input as Claude Code's, v first fails to load the file.

## Counting

The same events for r and v, in the same folders, one arm after the other, compared after every event: output, exit status, and every file in the made-up home. Left out is `AppData/Local/Microsoft`, where PowerShell itself keeps a record of its own start that is never the same twice; the plugin has nothing there.

- **PowerShell part:** Windows Server 2025, in Windows PowerShell 5.1 and PowerShell 7. All hook events of Claude Code's hook file, and both of Copilot's, each with the command in that file.
- **bash part:** Ubuntu 26.04, macOS 15 and Windows with Git Bash. The same events of Claude Code, and the start hooks of Codex and Copilot, for reading and with saving. Codex has no PowerShell code; on Windows the switch refuses it.
- **Random cases:** homes in ask and auto mode, with and without settings (the first session), with notes, a repo's notes, a planted notes file, a saved made-up secret, the guard switched off. The guard gets the cases of `dev/test_secret_guard.py` in both apps' forms and made-up texts from `test_windows.texts`. About one input in ten is cut off, empty or no JSON. Between the events notes are saved, replaced, removed and undone.
- **A plugin that lost a file:** in every sixth home of the PowerShell part Copilot's adapter, `find-secret.ps1` or `own.ps1` is missing, in both arms.
- **Time:** six hook calls in each PowerShell, 21 pairs by turns.

Each run has 12 homes with 50 events each, for each PowerShell and for bash. Two of the homes are new to the plugin.

A guard that answers that it had no time is asked again, up to four times, in both arms; how often is reported.

## Conditions, fixed beforehand

Seeds 8841, 8842 and 8843, on each system. None has been used.

1. **The same:** every event gives the same exit status, output and files with r and v, in every run. An error text comes with both or with neither.
2. **Enough of each,** in every run and each PowerShell: at least 500 events; at least 20 starts in Copilot with notes in them; at least 20 calls refused and 20 let through by the guard, for Claude Code and for Copilot each; at least one first session. In the bash part outside Windows: at least 8 starts with notes in Codex and 8 in Copilot.
3. **Nothing else changed:** the plugin's files differ in `win/si.ps1`, `win/secret-guard.ps1`, `win/copilot.ps1` (gone) and `win/apps/copilot.ps1` (new), and in no other.
4. **Time:** v less r, the median of the 21 pairs, is at most 30 ms for each of the six calls.
5. **The definition:** the checks below pass on v, and failed on r.
6. **All jobs of the checks** are green on the same commit; only `docs` may fail, over the release texts.

To judge: the log of each job as `<job name>.txt` and the output of `gh run view RUN --json jobs` as `jobs.json` in one folder, then `python3 -I judge.py <folder>`.

One that does not hold: the change does not go out, and item 17 stays "part done". A missing or broken line of a run counts as a no.

A job of the checks that fails only on its own time limit, in code the change does not touch, is started again once, and both results are reported. The jobs of this experiment get no second go.

## The checks (`1925add2`)

- `dev/test_si.py`, on every system: the PowerShell core names no other app, comments included, and its adapters are under 150 lines.
- `dev/test_copilot_windows.py`, in both PowerShells: a made-up app is added with one file. Its start gets the notes in its own form, its chat is known, the guard refuses a key in the notes and nothing else, Copilot goes on as before, and no other file of the plugin differs.

On 0.2.135 with these checks, [run 51682071032](https://github.com/koenrohrer/self-improve/actions/runs/51682071032): two of the four new Windows checks failed in each PowerShell (the start and the guard of the made-up app), all others passed. The check in `dev/test_si.py` failed on a Mac.

## Not covered

- An entry of Claude Code's hook file with `args`, which it starts itself and without a shell. 0.2.135 has none; the speed work adds one that starts `secret-guard.ps1` once more, for commands in the notes' own folders. The probe leaves it out and says how many there are. The script behind it is counted by the other entries.
- Codex and Copilot with a real model.
- How an app comes to start the two commands: a real fourth app also needs its own hook file in the plugin, as Copilot has in `com.github.copilot/`. That file is outside the core.
- The adapter for Copilot still holds the choice of the notes that a session gets. On the bash side that is in the core (`lib/agents.sh`). The definition does not ask for it, and moving it would be a larger change.

## Known before the plan

**First trial on GitHub**, seeds 1 to 3 ([run 51685944115](https://github.com/koenrohrer/self-improve/actions/runs/51685944115)). Exit status, output and error texts were the same for all events, 600 in each run and shell. On Ubuntu, macOS and in Windows PowerShell 5.1 the files were too. In 5.1 the times were at most 7.3 ms apart. The trial did not hold, for two faults of the probe:

- PowerShell 7 writes a file about its own start into the made-up home (`StartupProfileData-NonInteractive`). It counted as a difference. Its folder is left out since then.
- After 5.1 the time part found its folder already there and stopped, so PowerShell 7 was not timed.

One number was changed, before the count: the starts in Copilot with notes were 22 and 24 in two runs, close to the 20 that are asked for, so chance alone could fail the count. The probe now draws more of these starts. The limits and minimum numbers of the conditions stay as they were.

A control with seed 4, with one word changed in Copilot's start text, was noticed: 42 and 51 outputs differed.


**Second trial**, seeds 5 to 7, with the repaired probe and only the jobs of this experiment ([run 51688080533](https://github.com/koenrohrer/self-improve/actions/runs/51688080533)). Conditions 1 to 4 held: all 9,000 events the same in exit status, output and files; at least 39 starts in Copilot with notes, 26 calls refused for Claude Code and 29 for Copilot in each run and PowerShell; v at most 10.0 ms slower; one answer asked again for lack of time. Conditions 5 and 6 cannot be judged there, as the checks did not run in it. In the run of the first trial condition 5 held; 6 did not, because the probe's own jobs were red.

A control with seed 8, with a fault planted in how Copilot's adapter reads a patch, was noticed, but only in 2 and 4 of 600 outputs. So a fault that touches one rare form of input shows in few events, and a rarer one could be missed. The fixed cases of `dev/test_copilot_windows.py` stand beside the count for that.

- The installed plugin's guard refused the shell command that was to write the probe, because its text names the plugin's own scripts. With the owner's yes it was written with the file editor instead.
- The judge gives the right answer on 26 made-up runs: one in which all is well, and 25 with one thing wrong.
- On the owner's Mac, seed 1, bash part: all 600 events the same. With one word changed in Codex's adapter as a control, the starts in Codex that got notes were reported as different, and nothing else.
