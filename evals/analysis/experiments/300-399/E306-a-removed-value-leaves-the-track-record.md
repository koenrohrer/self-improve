# Experiment 306: A value taken out of a note by hand leaves the track record with that turn

**Not released: condition 3 failed. The second try is experiment 313.** The plan came to `main` as `ef0a14fc`, before the count, then in `dev/drafts/by-hand/plan.md`. Its scripts and the patch now lie in `E306-set/`, as they were; where they name a path, it is the old one.

Written on 2026-12-25, before its counted run. Row 70 of `dev/IMPROVEMENTS.md`. The probe, the judge and the job lie beside this plan.

## Question

The plugin keeps a record of how often each note came up (`track.tsv`), with the note's own words, and a list of telling words (`track.keys`). When somebody takes a password out of a note by hand, is it out of both at the end of that turn, however it was taken out, on every system?

## What was found

By `probe.py` on Linux with bash 5.2 and made-up values, seed 1, 66 cases: 0.2.136 keeps the value in all 66. The version being joined after it (`c5c98402`: experiment 290 and `7fd39e60`) keeps it in 32:

1. A whole file deleted or renamed, when it holds no telling words: `working-style`, `conventions`, `about-me`, and topics that wait outside the session. 16 of 16.
2. An older copy put back in place of the note, with its old date. 12 of 12. `track.keys` could keep the value too, in small letters.
3. A line cut out while another session holds the note lock at the end of the turn. 6 of 6 after the next turn as well, since the plugin had already noted the file as read.

Cases of 2 and 3 were found by reading the code first and then run.

## The change

- `lib/track.sh`, `lib/turn.sh`: at the end of a turn the folders of the notes are compared with the record, which is written last. A folder that is newer was changed since, and then its notes are read again and the record is cleaned. For the repo's top folder, where other files change too, only the record is cleaned.
- When the lock is taken, `track.keys` gets an old date, so that the next turn takes every notes file for a changed one and cleans then. The same when a save in the middle of a turn renews the record.
- `win/track.ps1`: `7fd39e60` cleans the record at every end of a turn, and reads every note for that. Now only when a notes file, its folder or the history is newer than the record. The telling words are read again when the note's folder changed.

## Arms

r: 0.2.136, `0f8c3267`. v: `83b9124f`, the plugin of `c5c98402` with this change, which is `variant.patch`. The plugin of v also holds the other changes of the version it stands on; they are judged by their own plans.

## The probe

`probe.py`, 102 cases a run. Six places: a topic that loads, `working-style`, `conventions`, `about-me`, a topic that waits outside the session, the repo's notes. Five ways: the line cut out, the only note cut out, the file deleted, the file renamed to `.bak`, an older copy put back. At once after the last turn or later; with the lock held; and with another note saved in the same turn. Then the time of a turn's end in pairs, r and v in turns, with 24 topics.

On a Mac's bash 3.2, which compares whole seconds, "at once" waits 1.1 seconds after the last turn.

## Trials

- Trial 1, seed 1, v `a1facc24` ([run](https://github.com/koenrohrer/self-improve/actions/runs/51800680021)): condition 1 and 2 held on all five, 0 of 510 values left in v, 345 of 510 in r. **Condition 3 did not hold in PowerShell:** 171 ms longer in 5.1 and 189 ms in 7, 40 allowed; 0.6 ms on Ubuntu, 1.6 on macOS, 7.8 in Git Bash. The cause is the cleaning at every turn that `7fd39e60` brought. The limit stays; PowerShell now looks at the dates first.
- Trial 2, seed 2, v `e7516af3`'s plugin, the same as in `83b9124f` ([run](https://github.com/koenrohrer/self-improve/actions/runs/51802673667)): conditions 1 to 3 hold. 0 of 510 values left in v, 345 of 510 in r. A turn's end in which nothing changed takes 0.5 ms longer on Ubuntu, 1.2 on macOS, 7.8 in Git Bash, 17.7 in PowerShell 5.1 and 16.4 in 7. `dev/test_track.py` passes in both PowerShells.

## Conditions, fixed before the counted run

Trial seeds 1 to 9; counted seeds 3061, 3062 and 3063. Ubuntu 26.04 and macOS 15 with bash, Windows Server 2025 with Git Bash, PowerShell 5.1 and 7. In each run:

1. **Gone:** in v no file named `track.*` and no temp file beside it holds the value after that turn, in any capitals: 0 of 102. With the lock held: after the next turn.
2. **It was there:** in both arms the value was in the record before, in every case.
3. **Time:** the end of a turn in which nothing changed takes v at most 5 ms longer than r, 40 ms on Windows, median of the pairs. These are the limits of experiment 290.
4. **All jobs of the checks pass** on v, in a run started by hand. As in the plan of 290, the check of `test_docs.py` that wants the number of checks in the changelog's newest entry is excepted until a release writes it. A job that fails on a time limit in code this change does not touch is started again once, and that is said.

`judge.py` judges 1 to 3. A missing or broken line is a NO. If a condition does not hold, the change is not released.

## Known limits

- A file overwritten in place by an older copy that keeps its old date (`cp -p`) shows neither a new date nor a changed folder. Bash does not see it until something else in that folder changes.
- A value the plugin itself saved also stands in `history.md` and `log.md`. After a change by hand it stays there, and in the record made from the history; the scan names both files.
- A turn that is broken off has no end: the next one cleans.

## Result

Counted once on 2026-12-25, v `83b9124f` ([run](https://github.com/koenrohrer/self-improve/actions/runs/51807362430)), all 15 jobs to their end:

```
condition 1: yes, values left in a track file: v 0 of 1530, r 1035 of 1530
condition 2: yes, every value was in the record before it was taken out
condition 3: NO, the end of a turn in which nothing changed, v less r, at most: ubuntu-26.04 bash 0.69 ms, macos-15 bash 2.38 ms, windows-2025 bash 19.87 ms, windows-2025 5.1 24.62 ms, windows-2025 7 48.24 ms; 2 wrong: windows-2025 7 3062: 41.02 ms | windows-2025 7 3063: 48.24 ms
condition 4, the jobs of the checks: see the plan
FAILED: 3
```

**Condition 3 did not hold: the change is not released.** In PowerShell 7 the end of a turn took 17.3, 41.0 and 48.2 ms longer, with 40 allowed. The other systems stayed within their limits. Conditions 1 and 2 held in every run. Condition 4, on the same plugin ([run](https://github.com/koenrohrer/self-improve/actions/runs/51804586253)): 57 of 58 jobs passed, and `docs` failed only over the excepted number of checks.

**What this cannot show:** a real person's edit in a real editor, a real Windows laptop, and other sizes of notes: the time was taken with 24 topics of 12 notes. The time in PowerShell came from 15 pairs a run and scatters a lot from one machine to the next.
