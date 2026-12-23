# Experiment 267: a note is found by requests that need it, third count

Written on 2026-12-23, before this run, after the results below were seen.

**Counted:** r is `c37c12e4`, v is `746c1ef2` (branch `side/stack-133c`), the two commits of [265](E265-found-by-meaning-again.md), run from the joint state `52b4f357`.

## Why again

265 came out by its second outcome: only the first condition failed, and at least 15 more were found with each writer. But it stands on the change of 264, which failed on a condition about the old version, and its plan says that it is not released then. 266 counts that change again, and this one runs beside it.

## Seen before this plan

262 and 265 gave the same numbers: found with Opus's words 54 -> 69 of 100, with Sonnet's 45 -> 77, and 70 were needed with each. The other eight conditions held both times. The change, the probe, the judge and the requests are the same, so the same 69 is to be expected: only times and the other jobs can come out differently.

## Counting and what follows

As in [`E262-found-by-meaning.md`](E262-found-by-meaning.md), with its files in `E262-set/`, its conditions and its limits, on seeds 7031, 7032 and 7033. The second outcome applies too: if only the first condition fails and at least 15 more are found with each writer, the change is released as an improvement, if 266 holds. Item 7 of `dev/IMPROVEMENTS.md` stays open either way.
