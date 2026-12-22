# Results of the judged run, 2026-12-21

On b6c6758, `windows-2025`, VS Code 1.151.1, seeds 1 to 3, r = the port alone (f2dceeb). Judged run: https://github.com/koenrohrer/self-improve/actions/runs/50967890698. All checks: https://github.com/koenrohrer/self-improve/actions/runs/50967886506.
After that commit only the drafts and one sentence of the guide (the measured time) changed.

| Condition | Result | Holds |
|---|---|---|
| start | rules, personal notes, how to save, the repo's note: each once, in 6 of 6 runs of the app (r: none in 6 of 6) | yes |
| save | the app 11 of 11 in 6 of 6 runs; 72 of 72 facts with odd signs saved and read back | yes |
| guard | the app 18 of 18 denied (r: 6 of 18). 1,350 comparisons on the guard's own cases and 360 on made-up texts, 94 of them refused: 0 missed, 0 false alarms | yes |
| other work | 0 of 36 denied (r: 0 of 36) | yes |
| bad days, no doubles | 281 of 281 in 6 of 6 runs | yes |
| time | one guard start for a note: 35 to 77 ms more than the port's own (allowed: 150). An ordinary edit 0.23 to 0.35 s, a write to the notes 0.38 to 0.60 s | yes |
| Claude Code | `hooks.json` unchanged. The checks on macOS 15, Ubuntu 24.04 and 26.04 and Windows 2025 pass (19 of 20 jobs), the real Claude Code on Windows 24 of 24. The red job is `docs`, red in r too, see below | yes |

The six ordinary calls together took 3.9 to 6.4 s in v and 14.7 to 24.6 s in r, because r starts the guard once for each of its entries.

Red in both arms: `docs`, one check of 25, "the script-check count of the newest entry". The number is written at the release (r: "says 1006, ran 1071"; v: "says 1036, ran 1072").

**One failure outside this part, not explained.** `dev/check.py` on the owner's Mac, 1063 of 1064: "six sessions writing ten notes each to one file lose none" found 57 lines of 60, with a load of about 100.
That run was itself part of the load: it is the whole suite, started here at 23:03 while `QUIET` asked for light work only, beside the release run of 211. It should have run on GitHub.
This part changes neither the bash scripts nor that test. Repeated twice with the replies kept (load 60 to 77): 60 of 60 saved, and it passes on GitHub's macOS and both Ubuntus. The test throws the replies away, so it is not known whether
the three were refused with "Not saved: another session is writing notes" or lost behind a `Saved:`. Keeping the replies in that test would tell.

**Open: one app run did not finish.** Trial of the probe as `python -I -X utf8`, seed 90, https://github.com/koenrohrer/self-improve/actions/runs/50970732927: 5 of 6 jobs complete and as in the judged run. In the job `app` with PowerShell 7, arm v,
a turn in the part after VS Code is closed and opened again did not end ("the turn did not end; asked the model 0 times"), so `next_day` is missing and `resumed` holds the error text. By the plan's condition 1 that run does not pass. Cause not looked into: VS Code, the driver or the
start hook. Seen once; the 6 app runs of the judged run and the 2 of the checks on the same code finished.
**The driver hides it:** the line still says `"failed": 0, "of": 11` and the job is green. Judge by `next_day` and `resumed`, not by `failed` alone, until `dev/test_copilot_app.cjs` counts an unfinished turn as a failure.
