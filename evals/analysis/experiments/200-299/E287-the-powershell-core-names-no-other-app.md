# Experiment 287: the PowerShell core names no other app (item 17 of `dev/IMPROVEMENTS.md`)

Written on 2026-12-24, before its counted run. The probe, the judge and the jobs lie beside this plan in `E287-set/`, with `R_COMMIT`, `V_COMMIT` and `[SEEDS]` as stand-ins; `try_judge.py` tries the judge on made-up logs.

## Counted together with others

Experiments 287 to 294 and 298 are counted in one run, on one commit that holds all their changes, with the jobs of the count on top. `dev/drafts/joint-136/` puts it together and judges it: r, v and the seeds stand in one table in `count.py`.

- **v is not this change alone, but the stack with every change.** So what is seen is what a user of the next version gets. Here r is the stack without this change, because condition 3 asks for every file that differs.
- **The jobs of the checks** are judged on all changes together.
- If one experiment does not hold, its change is taken out and all release checks run again on what is left.

## Question

On Windows without Git Bash, `win/si.ps1` and `win/secret-guard.ps1` name Copilot to call its adapter. Can they load the adapter by its name instead, so that another app needs one file more and no change to the core, while everything that Claude Code, Codex and Copilot get stays the same?

## The change

r: `1db175a9`, the stack without this change: 0.2.135 with those of 288 to 294 and 298. v: `fca73b61`, the stack with all nine, so the two differ by this change alone. The trials had r `2f6c770c` (0.2.135) and v `b3473916`, which differ by the same change (`E287-variant.patch`; its checks are `E287-set/tests.patch`).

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

- **PowerShell part:** Windows Server 2025, in Windows PowerShell 5.1 and PowerShell 7. All hook events of Claude Code's hook file, and both of Copilot's, each with the command in that file. Since experiment 291 there are two commands for the guard, and each event draws one of them.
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
6. **All jobs of the checks** are green on the same commit; only `docs` may fail, over the release texts. The judge asks this of every job of the run, so also of the probes of the other experiments.

To judge: the log of each job as `<job name>.txt` and the output of `gh run view RUN --json jobs` as `jobs.json` in one folder, then `python3 -I judge.py <folder>`. `dev/drafts/joint-136/judge.py` does all of it.

One that does not hold: the change does not go out, and item 17 stays "part done". A missing or broken line of a run counts as a no.

A job of the checks that fails only on its own time limit, in code the change does not touch, is started again once, and both results are reported. The jobs of this experiment get no second go.

## The checks (`1925add2`)

- `dev/test_si.py`, on every system: the PowerShell core names no other app, comments included, and its adapters are under 150 lines.
- `dev/test_copilot_windows.py`, in both PowerShells: a made-up app is added with one file. Its start gets the notes in its own form, its chat is known, the guard refuses a key in the notes and nothing else, Copilot goes on as before, and no other file of the plugin differs.

On 0.2.135 with these checks, [run 51682071032](https://github.com/koenrohrer/self-improve/actions/runs/51682071032): two of the four new Windows checks failed in each PowerShell (the start and the guard of the made-up app), all others passed. The check in `dev/test_si.py` failed on a Mac.

## Not covered

- An entry of Claude Code's hook file with `args`, which it starts itself and without a shell. 0.2.135 has none; experiment 292 adds one that starts `secret-guard.ps1` once more, for commands in the notes' own folders. The probe leaves it out and says how many there are. The script behind it is counted by the other entries.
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

**First rehearsal of the joint run**, seeds 11 to 13, without 291 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51693165632)): all six conditions held. All 9,000 events the same, v at most 10.8 ms slower, 49 of 49 jobs of the checks.

Then 291 came in and brought a second command for the guard. The probe stopped at its own check that no hook is left out. It draws one of the two for each event now; the time is taken with the usual one, as before.

**Second to fourth rehearsal**, each on one commit with all jobs of the checks:

| Seeds | The stack | Verdict |
|---|---|---|
| 14 to 16 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51697913497)) | with 291 | all conditions held; v at most 9.1 ms slower |
| 17 to 19 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51702440706)) | with 290 and 291 | conditions 1 to 5 held, at most 10.3 ms; **condition 6 did not**, 48 of 49 jobs of the checks |
| 21 to 23 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51706685980)) | complete, with 292 | all conditions held; at most 8.4 ms; 49 of 49 |

One check job failed there, for a reason outside this change: the real app without Git Bash, where the guard let one key through. The test's home folder has a random name, and a name with `id` as a part of its own in front of the value makes the guard take the value for an id. The name was not printed, so this is the likely cause and not a proven one; the bash guard of 0.2.135 does the same on a Mac.

Rehearsals 1 to 4 were made without the change of 293, which closes the gap with `id`, without that of 298, and without the later repairs of 290 and 292.

**Fifth rehearsal**, seeds 31 to 33, the stack with 293 and 298 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51730574656)): **condition 2 did not hold.** With seed 32 the bash part had 7 starts in Copilot with notes on Ubuntu and macOS, 8 are asked for: chance, as Copilot was mostly drawn switched off. Condition 6 did not either, because of the probe of 298. All 9,000 events were the same.

**Changed before the count:** in bash each home now has three starts in both apps right after they are switched on, not one. With seed 32 that gives 29 in place of 7. The minimum numbers stay.

**Sixth rehearsal**, seeds 47 to 49, with the repaired probes and the last repairs of 293 and 298 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51736735933)): conditions 1 to 4 held; 9,000 events the same, at most 8.2 ms slower. One job of the checks failed in it on its own time limit, in code no change touches: with a team remote that never answers a start took 1.90 s in place of 0.89, 1 s more allowed. It was started again once, as the plan of 287 allows, and passed. So 5 and 6 hold with the second start only.

## Result

Counted once, together with the others of 287 to 294 and 298, on commit `3d31a66c` ([run](https://github.com/koenrohrer/self-improve/actions/runs/51752999907)), judged with this experiment's judge:

```
condition 1: yes, 9000 events, the same: same exit 9000, same output 9000, error text in both or none 9000, same files 9000; asked again for lack of time 0
condition 2: yes, enough of each; the fewest: Copilot start: with notes 41, Claude Code PreToolUse: refused 25, Copilot guard: refused 35
condition 3: yes, the files that differ: hooks/win/apps/copilot.ps1, hooks/win/copilot.ps1, hooks/win/secret-guard.ps1, hooks/win/si.ps1
condition 4: yes, v less r, at most: Copilot start 7.3 ms, Copilot guard, another file 4.6 ms, Copilot guard, a note 4.2 ms, Claude Code session start 5.4 ms, Claude Code request 8.2 ms, Claude Code guard, a note 5.3 ms
condition 5: yes, the checks of the definition: copilot-windows (hooks 5.1), copilot-windows (hooks 7), scripts (ubuntu-26.04, test_si), scripts (ubuntu-24.04, test_si), scripts (macos-15, test_si), windows (check)
condition 6: yes, 186 of 187 jobs green, docs: failure (changelog: the script-check count of the newest entry is what the tests run )
ALL HOLD
```

**All conditions hold.** Released in 0.2.136. What went out is the stack without 290 and 298, `c73c7fb5`, on which every check passed ([run](https://github.com/koenrohrer/self-improve/actions/runs/51759752321)).
