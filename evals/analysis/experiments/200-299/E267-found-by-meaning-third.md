# Experiment 267: a note is found by requests that need it, third count

Written on 2026-12-23, before this run, after the results below were seen.

**Counted:** r is `c37c12e4`, v is `746c1ef2` (branch `side/stack-133c`), the two commits of [265](E265-found-by-meaning-again.md), run from the joint state `52b4f357`.

## Why again

265 came out by its second outcome: only the first condition failed, and at least 15 more were found with each writer. But it stands on the change of 264, which failed on a condition about the old version, and its plan says that it is not released then. 266 counts that change again, and this one runs beside it.

## Seen before this plan

262 and 265 gave the same numbers: found with Opus's words 54 -> 69 of 100, with Sonnet's 45 -> 77, and 70 were needed with each. The other eight conditions held both times. The change, the probe, the judge and the requests are the same, so the same 69 is to be expected: only times and the other jobs can come out differently.

## Counting and what follows

As in [`E262-found-by-meaning.md`](E262-found-by-meaning.md), with its files in `E262-set/`, its conditions and its limits, on seeds 7031, 7032 and 7033. The second outcome applies too: if only the first condition fails and at least 15 more are found with each writer, the change is released as an improvement, if 266 holds. Item 7 of `dev/IMPROVEMENTS.md` stays open either way.

## Result

Counted on 2026-12-22 and 2026-12-23 with the other changes of the version ([run](https://github.com/koenrohrer/self-improve/actions/runs/51264241382)), judged once with `judge.py`:

```
condition 1: NO, opus 54 -> 69 of 100; sonnet 45 -> 77 of 100
condition 2: yes, opus all three 49 -> 26, single ones 13 -> 10, without words 30, long ones 36 -> 16; sonnet all three 51 -> 23, single ones 13 -> 10, without words 30, long ones 38 -> 13
condition 3: yes, opus 11 -> 10; sonnet 11 -> 6
condition 4: yes, opus 45 -> 49; sonnet 52 -> 54
condition 5: yes, opus 33 -> 48; sonnet 28 -> 68
condition 6: yes, r [1, 42, 12, 18], s [1, 42, 12, 18]
condition 7: yes, ms more without words, opus, sonnet: {'windows-2025': [0.5, -1.7, -1.4], 'ubuntu-26.04': [0.2, -1.0, -0.8], 'macos-15': [0.4, -0.8, -0.6]}, longer texts 0
condition 8: yes, s more, first and later: {'windows-2025': [-0.02, -0.02], 'ubuntu-26.04': [-0.09, -0.1], 'macos-15': [0.0, -0.05]}
condition 9: yes, 44 of 44 jobs passed; they ran on v's plugin: yes; longest part 583 lines
only 1 fails; found at least 15 more with each writer: yes, released as an improvement and item 7 stays open (15 more)
FAILED: 1
```

Only the first condition fails, by one request with Opus's examples, in every one of the three counts (262, 265, 267). The change was not touched between them.

**released in 0.2.133** as an improvement, by the plan's second outcome; item 7 stays open.
