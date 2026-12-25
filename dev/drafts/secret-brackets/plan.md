# Experiment 290: a password in round brackets is caught, and a removed value stays in no copy (draft)

Written on 2026-12-24, before its counted run. Not in the list of experiments yet: the trial comes first.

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

`topic_keys`, which picks the telling words of a topic, stops at the ten it keeps and lowers the letters once per file: the same words, sooner.

## Trials so far

- Trial 1, seeds 1 to 3, run 51694599865: a NO. On Windows the probe of the copies stopped, as its own files had other line ends and paths there; repaired. All jobs of the checks passed but the excepted one.
- Seed 4, run 51696242758: that probe alone on Windows, to see it work.
- Trial 2, seeds 5 to 7, run 51696685610: a NO. Conditions 1 to 4 held; condition 5 did not, as 30 KB of code full of brackets took 238 ms longer in one of three runs on macOS. The limit stays. `unwrap_round` no longer keeps the text before each bracket at hand, only looks it up at a hit: the same result on 3,000 made-up texts, and 26 ms instead of 107 on a Mac.
- Trial 3, seeds 4, 8 and 9, run 51698657357, v `03be698a`: conditions 1 to 5 hold. On a quiet Mac condition 6 held for the same version (seed 2, slowest text 1,437 ms).

## Arms

r: the released 0.2.136. v: the join of the next version without experiment 295, which goes on where this one ends. Set before the count, after a first trial in which the released version was r and the neighbouring changes were counted along; the table is in `dev/drafts/next-version/README.md`.

## The probes

- `round.py`: 102 lines with a value in round brackets, and the same in `<...>`; remarks in brackets behind the same words; all harmless texts of the repo (the tables of the guard's own test, the lines recorded for experiments 150 to 153, every line of this repo with such a bracket); the 40 planted secrets of experiment 196, as they are and with round brackets; the time in pairs. `SET=trial` has the wordings used while the change was made, `SET=counted` others.
- `copies.py`: a value is saved by r with the guard off, then taken out with v in four ways: replaced or removed by the plugin, edited by hand in the note only, and by hand in every line the scan names. In three places (a topic that loads, one that does not, the repo's notes), three forms, with the page refresh on and off. It looks through every file for the value or a half of it. It also times the end of a turn in pairs.

## Conditions, fixed before the trial

Trial seeds 1 to 9 with the trial's wordings. Counted seeds 8290, 8291 and 8292 with the others. Ubuntu 26.04, macOS 15 and Windows Server 2025 (Git Bash). In each run:

1. **Caught:** v stops at least 95% of the 102 lines, and its scan names at least 95%.
2. **Nothing harmless refused:** v refuses and names none of the remarks, and none of the repo's harmless texts and lines that r lets through. It lets nothing through that r stops.
3. **The planted ones:** v finds at least 38 of the 40, in both forms, names none of the clean lines and prints no value (Ubuntu and macOS).
4. **No copy:** from the end of the turn on, no file holds the value or a half of it. Excepted after an edit of the note alone: `log.md` and `history.md` if the scan names both, and the page and the use record, which are made from them. Excepted after a cure by hand with `page_refresh: off`: the page, if the scan says so. No value in any reply.
5. **Time, v less r, median of the pairs:** a note at most 1 ms (Windows 5 ms); 30 KB at most a tenth of r's time, and never judged below 1 ms (Windows 5 ms); the end of a turn in which nothing changed at most 5 ms (Windows 40 ms); one after a change by hand at most 400 ms (Windows 3,000 ms). That last limit was 150 ms in the first draft, a guess; tried on a Mac before the trial, the turn took 935 ms longer, and 236 ms after `topic_keys` was made to start one program per file instead of one per note. The hook runs in the background, so no one waits for it, and a save by the plugin has always done the same work.
6. **The limits of experiment 281, on a quiet Mac:** 200 KB of ordinary text in under 1.5 s, a note in under 15 ms, median, with `dev/drafts/long-notes-time/timing.py`.
7. **All jobs of the checks pass** on the commit of the run, the comparison of bash with PowerShell included. One check of `test_docs.py` is excepted, known before the run: the changelog's newest entry has the number of checks of 0.2.135 until the release writes its own.

`judge.py` judges 1 to 5 from the logs. A missing or broken line is a NO. If a condition does not hold, the change it belongs to is not released.
