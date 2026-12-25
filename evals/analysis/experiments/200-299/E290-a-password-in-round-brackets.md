# Experiment 290: a password in round brackets is caught, and a removed value stays in no copy

Written on 2026-12-24, before its counted run. The probes, the judge and the jobs lie beside this plan in `E290-set/`, with `R_COMMIT`, `V_COMMIT`, `[SEEDS]` and `WORDS` as stand-ins.

## Question

Two faults found while other plans were made, both seen again on 0.2.135 with made-up values:

1. **`password: (x)` is let through.** The guard knows a generated value in quotes and in `<...>`, but not in round brackets. The note is written, goes into the log, the page and the synced folder, and the scan names nothing.
2. **A removed value stays in copies.** The plugin keeps parts of the notes beside them. After a value was taken out of a note, `told.cache` held it until the next session or longer, and others did too. The scan did not name `told.cache`.

Does the guard catch the first without refusing remarks in brackets, and is a removed value gone from every copy at the end of the turn, without a slower check or a slower end of a turn?

## The change

- **Brackets** (`secret-guard.sh`: `unwrap_round`; `win/find-secret.ps1`: `UnwrapRound`). A value in round brackets counts when it stands right behind ":", "=" or "is", has no blank and no quote in it, has a digit, and is a generated value by the rule for `<...>`. The rest of the rules then decide as if the brackets were not there.
- **Copies.** `forget`, which takes a secret out of the log and the history when the plugin removes it, also empties `told.cache` and the page. At the end of a turn in which a note was changed by hand, the words, the telling words, the use record and the told lines follow the notes. A start of a session does it for the told lines too. Of `related.txt` the scan reads the words, and no longer the note behind them: that is named in its own file, and its line in `related.txt` goes by itself, while a line edited there by hand kept pieces of the value among its words. With `page_refresh: off` the scan says that the page has to be built again.

| Copy | Follows a change by the plugin | Follows a change by hand |
|---|---|---|
| `told.cache` | at once | at the end of the turn, or at the next session start |
| `notes.html` | at once empty, built at the end of the turn | at the end of the turn; with `page_refresh: off` the scan names it |
| `related.txt`, `track.keys`, `track.tsv`, `notes/.related`, `notes/.keys`, the index | at the end of the turn at the latest | at the end of the turn |
| `log.md`, `history.md` | at once | no: they are the record of changes; the scan names them |
| the synced folder | with the next sync | with the next sync |

Known limits: words and a number, "(Summer2026)", are taken for a remark, as in `<...>`. So is a value without a digit. "password (x)" without a separator is not read.

**Repaired after the trials, before the count (2026-12-25).** A long text with many generated values in round brackets became slow: for each one the guard copied the text before it and gave its rules 200 more signs to read. A build log of 130 KB with `commit: (twelve signs)` on each line took 5 to 11 times as long as with 0.2.135 on a Mac, and was refused as too long. Now a value is only looked at when the name of a secret stands before it on its own line, or on the line before when the value opens its line; in bash and in PowerShell. A first repair (`7d3c1499`) looked for the name in the 200 to 400 signs before. That was not enough: with "token" on every twentieth line the same log still took 4.4 to 4.7 times as long and was still refused, and it left PowerShell as it was. The probe `round.py` (trial wordings, seed 5, on a Mac) finds no difference between the two repairs: the same 101 of 102 lines stopped, nothing else refused. Condition 8 is new for this. The rehearsals 1 to 4 and the trials were made without the repair.

**Nothing that 0.2.135 stops is let through by the repair.** Shown on a Mac before the fifth rehearsal, with the bash guard; the PowerShell guard is asked in the rehearsal and in the count (condition 9).

- `round.py` without its times, seed 6, 0.2.135 against the repaired version: 0 of 2,054 texts and 0 of 2,145 texts and lines of the repo are stopped by 0.2.135 alone; 101 of 102 lines are stopped, no remark is.
- `lines.py`, 2,160 texts: the name and the value on one line, on the line before or further up, with other words between or not, the value in round brackets, in `<...>`, bare, and in brackets with blanks or quotes. Two drawn sets: 0.2.135 stops 405 and 410, the repaired version 560 and 565, and none of those 0.2.135 stops gets through.

**Not covered since the repair:** a value in round brackets whose name stands on an earlier line, when blanks, a list sign or other words stand before it on its own line, or a blank line or more lines lie between. Of these the version before the repair stopped 24 of 192 in the first set (a heading, "since May is (x)", "current = (x)"), the repaired one none, and 0.2.135 none either. `docs/limits.md` says so.

`topic_keys`, which picks the telling words of a topic, stops at the ten it keeps and lowers the letters once per file: the same words, sooner.

## Trials so far

- Trial 1, seeds 1 to 3, run 51694599865: a NO. On Windows the probe of the copies stopped, as its own files had other line ends and paths there; repaired. All jobs of the checks passed but the excepted one.
- Seed 4, run 51696242758: that probe alone on Windows, to see it work.
- Trial 2, seeds 5 to 7, run 51696685610: a NO. Conditions 1 to 4 held; condition 5 did not, as 30 KB of code full of brackets took 238 ms longer in one of three runs on macOS. The limit stays. `unwrap_round` no longer keeps the text before each bracket at hand, only looks it up at a hit: the same result on 3,000 made-up texts, and 26 ms instead of 107 on a Mac.
- Trial 3, seeds 4, 8 and 9, run 51698657357, v `03be698a`: conditions 1 to 5 hold. On a quiet Mac condition 6 held for the same version (seed 2, slowest text 1,437 ms).

- Rehearsal of the joint run, seeds 17 to 19, the stack without 292 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51702440706)): a NO. On one Mac `copies.py` stopped: a lock file was let go between listing the files and reading them. So the judge had no complete result for conditions 1 to 5; on the other machines nothing went against them. The probe skips a file that is gone now; no condition was changed. One of the 49 jobs of the checks failed as well. One check job failed there, for a reason outside this change: the real app without Git Bash, where the guard let one key through. The test's home folder has a random name, and a name with `id` as a part of its own in front of the value makes the guard take the value for an id. The name was not printed, so this is the likely cause and not a proven one; the bash guard of 0.2.135 does the same on a Mac.
- Rehearsal of the complete stack, seeds 21 to 23 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51706685980)), still with the probe as it was: conditions 1 to 5 held. 101 of 102 lines or more stopped, no harmless text refused, 360 values gone from every copy the scan does not name; 30 KB of code with brackets at most 49.75 ms longer, a note changed by hand 631.4 ms. 49 of 49 jobs of the checks. The repaired probe ran once on a Mac after that, seed 6, to its end.
- Condition 6 has not been measured on the stack yet. That is done on a quiet Mac before the count.

Rehearsals 1 to 4 were made without the change of 293, which closes the gap with `id`, without that of 298, and without the later repairs of 290 and 292.

- Fifth rehearsal, seeds 31 to 33, the stack with 293 and 298 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51730574656)): **condition 5 did not hold.** On one of three Macs a note with a remark took 1.23 ms longer, 1 allowed; 0.22 and 0.23 on the other two. The others held, 8 and 9 for the first time: at most 2.07 times as long, and 0 of 32,400 texts stopped by r alone.
- **Changed before the count:** `round.py` takes processor time, but for Windows, as the probe of 293 does. The clock counts what else a shared machine does. The limits stay.
- Sixth rehearsal, seeds 47 to 49 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51736735933)): conditions 1 to 5, 8 and 9 held; a note with a remark at most 0.78 ms longer, a long log at most 2.05 times as long. One job of the checks failed in it on its own time limit, in code no change touches: with a team remote that never answers a start took 1.90 s in place of 0.89, 1 s more allowed. It was started again once, as the plan of 287 allows, and passed.

## Arms

r: `2f6c770c`, 0.2.135. v: `fca73b61`, the stack with the changes of 287 to 294 and 298. These two changes alone are `E290-variant.patch`; their checks are `E290-set/tests.patch`. In trial 3 v was `03be698a`, r with these two changes alone.

Experiments 287 to 294 and 298 are counted in one run, on one commit that holds all their changes. `dev/drafts/joint-136/` puts it together and judges it. So a difference could also come from another of the changes. If one does not hold, its change is taken out and all release checks run again on what is left.

## The probes

- `round.py`: 102 lines with a value in round brackets, and the same in `<...>`; remarks in brackets behind the same words; all harmless texts of the repo (the tables of the guard's own test, the lines recorded for experiments 150 to 153, every line of this repo with such a bracket); the 40 planted secrets of experiment 196, as they are and with round brackets; the time in pairs. `SET=trial` has the wordings used while the change was made, `SET=counted` others.
- `copies.py`: a value is saved by r with the guard off, then taken out with v in four ways: replaced or removed by the plugin, edited by hand in the note only, and by hand in every line the scan names. In three places (a topic that loads, one that does not, the repo's notes), three forms, with the page refresh on and off. It looks through every file for the value or a half of it. It also times the end of a turn in pairs.

- `long.py`: the build log of condition 8, by the real hook, its start included.
- `lines.py`: the texts of condition 9.

## Conditions, fixed before the trial; 8 and 9 added later

Trial seeds 1 to 9 with the trial's wordings. Counted seeds 8290, 8291 and 8292 with the others. Ubuntu 26.04, macOS 15 and Windows Server 2025 (Git Bash). In each run:

1. **Caught:** v stops at least 95% of the 102 lines, and its scan names at least 95%.
2. **Nothing harmless refused:** v refuses and names none of the remarks, and none of the repo's harmless texts and lines that r lets through. It lets nothing through that r stops.
3. **The planted ones:** v finds at least 38 of the 40, in both forms, names none of the clean lines and prints no value (Ubuntu and macOS).
4. **No copy:** from the end of the turn on, no file holds the value or a half of it. Excepted after an edit of the note alone: `log.md` and `history.md` if the scan names both, and the page and the use record, which are made from them. Excepted after a cure by hand with `page_refresh: off`: the page, if the scan says so. No value in any reply.
5. **Time, v less r, median of the pairs:** a note at most 1 ms (Windows 5 ms); 30 KB at most a tenth of r's time, and never judged below 1 ms (Windows 5 ms); the end of a turn in which nothing changed at most 5 ms (Windows 40 ms); one after a change by hand at most 400 ms (Windows 3,000 ms). That last limit was 150 ms in the first draft, a guess; tried on a Mac before the trial, the turn took 935 ms longer, and 236 ms after `topic_keys` was made to start one program per file instead of one per note. The hook runs in the background, so no one waits for it, and a save by the plugin has always done the same work.
6. **The limits of experiment 281, on a quiet Mac:** 200 KB of ordinary text in under 1.5 s, a note in under 15 ms, median, with `timing.py` of `E281-set/`, on the plugin of v, seed 8296, once. The script does not start on a busy Mac.
7. **All jobs of the checks pass** on the commit of the run, the comparison of bash with PowerShell included. One check of `test_docs.py` is excepted, known before the run: the changelog's newest entry has the number of checks of 0.2.135 until the release writes its own.
8. **A long log (added on 2026-12-25, before the fifth rehearsal):** a build log of 130 KB with `commit: (twelve signs)` on each line, and the same with "token" on every twentieth line, takes v at most 2.6 times as long as r (median of seven pairs in each run), on every system, in Git Bash and both PowerShells too, and v does not refuse it in any of the runs. Where 0.2.135 itself refuses it as too long in that job, v may too, and that is said. On Ubuntu and macOS the ratio is of processor time, as other work on a shared machine is no part of it; Windows does not give that, so there it is the clock. The limit: on a busy Mac the repaired version came to 1.5 to 1.9 times, and the values that do stand behind a name have to be read by the rules, as they would without brackets. PowerShell was not measured before the limit was set.

9. **Nothing gets through that 0.2.135 stops (added on 2026-12-25, before the fifth rehearsal):** of the 2,160 texts of `lines.py` in each run none is stopped by r and not by v, on every system, in Git Bash and both PowerShells too, and r stops some of them.

`judge.py` judges 1 to 5, 8 and 9 from the logs, `dev/drafts/joint-136/judge.py` the jobs of the checks, and `timing.py` prints its own answer for 6. A missing or broken line is a NO. If a condition does not hold, the change it belongs to is not released.

## Result

Counted once, together with the others of 287 to 294 and 298, on commit `3d31a66c` ([run](https://github.com/koenrohrer/self-improve/actions/runs/51752999907)), judged with this experiment's judge:

```
condition 1: yes, of 102 lines with a value in round brackets r stops at most 0, v at least 98, its scan names at least 98
condition 2: yes, harmless texts that v refuses: remarks 0 of 1584; that v refuses and r does not: kept texts 0 of 18486, lines of this repo 0 of 19494
condition 3: yes, of the 40 planted v finds at least 40, with round brackets at least 40
condition 4: yes, 360 values taken out of a note, from the end of that turn on in no copy but those the scan names
condition 5: yes, v less r, at most: a note 0.34 ms, a note with a remark 0.76 ms, 30 KB of notes 5.01 ms, 30 KB of code with brackets 115.47 ms, nothing changed 17.1 ms, a note changed by hand 636.7 ms
condition 8: NO, a build log of 130 KB, v at most ubuntu-26.04 bash 1.97 times, macos-15 bash 2.01 times, windows-2025 bash 1.34 times, windows-2025 powershell 1.4 times, windows-2025 pwsh 1.32 times as long as r; 1 wrong: macos-15 8291 bash, token on each 20th line: 1.97 times as long, v said ['allowed', 'late'], r ['allowed']
   ubuntu-26.04 8290 bash, no name: r 0.35 s, v 0.6 s, slowest 0.6; r said allowed, v allowed
   ubuntu-26.04 8290 bash, token on each 20th line: r 0.99 s, v 1.93 s, slowest 1.93; r said allowed, v allowed
   ubuntu-26.04 8291 bash, no name: r 0.43 s, v 0.72 s, slowest 0.73; r said allowed, v allowed
   ubuntu-26.04 8291 bash, token on each 20th line: r 1.38 s, v 2.68 s, slowest 2.7; r said allowed, v allowed
   ubuntu-26.04 8292 bash, no name: r 0.63 s, v 1.06 s, slowest 1.13; r said allowed, v allowed
   ubuntu-26.04 8292 bash, token on each 20th line: r 1.81 s, v 3.57 s, slowest 3.58; r said allowed, v allowed
   macos-15 8290 bash, no name: r 0.81 s, v 1.47 s, slowest 1.62; r said allowed, v allowed
   macos-15 8290 bash, token on each 20th line: r 2.21 s, v 4.31 s, slowest 4.68; r said allowed, v allowed
   macos-15 8291 bash, no name: r 0.96 s, v 1.8 s, slowest 2.54; r said allowed, v allowed
   macos-15 8291 bash, token on each 20th line: r 2.77 s, v 5.38 s, slowest 6.39; r said allowed, v allowed/late
   macos-15 8292 bash, no name: r 1.0 s, v 1.67 s, slowest 1.9; r said allowed, v allowed
   macos-15 8292 bash, token on each 20th line: r 2.41 s, v 4.68 s, slowest 5.17; r said allowed, v allowed
   windows-2025 8290 bash, no name: r 2.27 s, v 3.0 s, slowest 3.22; r said allowed, v allowed
   windows-2025 8290 bash, token on each 20th line: r 6.52 s, v 6.99 s, slowest 7.01; r said allowed/late, v late
   windows-2025 8290 powershell, no name: r 0.69 s, v 0.76 s, slowest 2.82; r said allowed, v allowed
   windows-2025 8290 powershell, token on each 20th line: r 0.84 s, v 1.18 s, slowest 1.19; r said allowed, v allowed
   windows-2025 8290 pwsh, no name: r 0.69 s, v 0.75 s, slowest 0.88; r said allowed, v allowed
   windows-2025 8290 pwsh, token on each 20th line: r 0.75 s, v 0.99 s, slowest 1.02; r said allowed, v allowed
   windows-2025 8291 bash, no name: r 1.95 s, v 2.62 s, slowest 2.65; r said allowed, v allowed
   windows-2025 8291 bash, token on each 20th line: r 6.45 s, v 6.95 s, slowest 7.28; r said allowed/late, v late
   windows-2025 8291 powershell, no name: r 0.67 s, v 0.73 s, slowest 2.86; r said allowed, v allowed
   windows-2025 8291 powershell, token on each 20th line: r 0.84 s, v 1.18 s, slowest 1.19; r said allowed, v allowed
   windows-2025 8291 pwsh, no name: r 0.67 s, v 0.75 s, slowest 0.86; r said allowed, v allowed
   windows-2025 8291 pwsh, token on each 20th line: r 0.74 s, v 0.94 s, slowest 1.01; r said allowed, v allowed
   windows-2025 8292 bash, no name: r 2.78 s, v 3.56 s, slowest 4.06; r said allowed, v allowed
   windows-2025 8292 bash, token on each 20th line: r 7.05 s, v 6.96 s, slowest 7.29; r said late, v late
   windows-2025 8292 powershell, no name: r 0.89 s, v 0.96 s, slowest 3.24; r said allowed, v allowed
   windows-2025 8292 powershell, token on each 20th line: r 1.04 s, v 1.35 s, slowest 1.37; r said allowed, v allowed
   windows-2025 8292 pwsh, no name: r 0.8 s, v 0.92 s, slowest 1.04; r said allowed, v allowed
   windows-2025 8292 pwsh, token on each 20th line: r 0.89 s, v 1.16 s, slowest 1.19; r said allowed, v allowed
condition 9: yes, of 32400 texts r stops 6106 and v 8418; stopped by r and not by v: 0
condition 6, the 200 KB on a quiet Mac, and condition 7, the jobs of the checks: see the plan
FAILED: 8
```

Condition 6, on the owner's quiet Mac, 200 KB with seed 8296: the slowest text 1294 ms, the middle one 1034.0 ms, a note at most 12.1 ms.

**Condition 8 did not hold.** The change is not in 0.2.136. What went out is the stack without 290 and 298, `c73c7fb5`, on which every check passed ([run](https://github.com/koenrohrer/self-improve/actions/runs/51759752321)).
