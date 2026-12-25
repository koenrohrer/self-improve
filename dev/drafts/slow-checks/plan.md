# Experiment 308, draft plan: the guard on text full of quotes, and a trial that ends without a word (rows 74 and 75)

It goes to `main` before the deciding run, which is judged once. The looks below are not that run. The change is `variant.patch` in this folder,
against ac72c5bb on `side/next-join`: the next version without 295 and 299, whose count did not hold. An earlier form of this plan stood on the join with
them; the change itself and the limits are the same.

## What was seen before

- Row 74: the guard is slow, not only the machine. On an idle Windows machine of GitHub's (run 51800586215, nine calls each, by turns)
  "250 KB skill full of escaped quotes" took 3.22 s in 0.2.136, 2.70 s in the join of the next version (c5c98402) and 1.63 s with this
  change; "key at the end of a 250 KB skill" 3.19, 2.67 and 1.62 s. On its Mac, with bash 3.2: 3.42, 3.39 and 1.67 s, and 2.79, 2.77 and 1.27 s.
- Row 75: one trial printed nothing, neither output nor error (run 51777137874, job "windows (check)"). The test did not keep the exit code; now it does.
  It did not come back: 880 trials by themselves (run 51800586215) and 193 beside the test files that ran next to it that day (run 51802989501) all
  answered. So the cause is not known, and the change only makes such an end visible.

## The change

1. `secret-guard.sh`, `parse`: an escaped quote is asked for first, in one step. `unescape_old` (bash 3.2 only) walks the text once in place of twice.
2. `si.sh try-skill` (`mode_try_whole` in `lib/try.sh`): the trial runs in a shell of its own, and a trial that does not come to its end is named, with its code. The skill says
   what to do then, also when nothing came back at all.

## Before the deciding run

The answers are compared first: 12,000 made-up texts (whole calls with quotes, backslashes, escapes, letters of other scripts and some that are no JSON)
through the parser and the unescaping of the old and the new guard, in bash 3.2 and 5, with and without a UTF-8 language. All must be the same.

Done with `compare_guard.py` on 2026-12-25 (run 51835264059 with the old guard of ac72c5bb, seeds 1 to 3 of 4,000 each; run 51807831815, before 295 and 299 came out, said the same): 0 of 12,000 answers differ, in bash 5.2 on Linux and in bash 3.2 on a
Mac, with no language set and with a UTF-8 one; a guard with a fault put in on purpose was found out in 959. Not compared in Git Bash. The owner chose GitHub's
machines, because a permission check had refused the command here. If the guard changes before the deciding run, it is done again.

## Counting, on Windows, macOS and Linux, 0.2.136 (89613494) and ac72c5bb as the other arms

- Time: the two large checks and a small call, nine calls each, by turns with the other arms. A small call is compared with both of them. On Linux condition 1 is told, not judged; condition 3 is judged everywhere.
- Answers: every check of `dev/test_secret_guard.py`.
- Trials: every check of `dev/test_try.py`, among them the three that end a trial by force.

The run is `run.yml` in this folder, on the branch `ci/slow-checks-308`. A job that ends by a fault of the machine, before it has measured anything, is run again; nothing else is.

## What follows, fixed beforehand

It is released when all of these hold, and otherwise stays out:

1. the median of each large check is at most 0.75 of that of 0.2.136 on Windows and on macOS;
2. no made-up text got another answer in the comparison before the run, and no check of the guard fails;
3. a small call takes no more than 5 ms longer at the median;
4. each trial that is ended by force says so and keeps no skill, and no other check of a trial changes.

## Result (2026-12-25, run 51839851845, commit b28db0d6 on `ci/slow-checks-308`)

**It did not pass: condition 4 does not hold on the Mac. Nothing of it is released.** Eight of nine jobs passed; none was run again.

| | Windows | macOS | Linux |
|---|---|---|---|
| "full of escaped quotes", median: 0.2.136, ac72c5bb, this change | 2.246, 1.884, 1.214 s | 3.796, 3.507, 1.641 s | 1.134, 0.990, 0.573 s |
| "key at the end", the same | 2.232, 1.877, 1.204 s | 3.420, 3.352, 1.459 s | 1.131, 1.001, 0.575 s |
| a small call, the same | 35, 36, 36 ms | 9, 10, 10 ms | 6, 5, 5 ms |
| checks of the guard | 418 of 418 | 418 of 418 | 418 of 418 |
| checks of a trial | 167 of 167 | **175 of 176** | 173 of 173 |

1. Holds: 0.54 of the time of 0.2.136 on Windows for both checks, 0.43 on macOS.
2. Holds: 0 of 12,000 answers differed before the run, and no check of the guard failed.
3. Holds: at most 1 ms longer.
4. **Does not hold.** On the Mac "a trial that is ended by the system says that it was cut off" failed: the trial was kept, `Saved: new skill release`.

Why, read afterwards: the fault is in the test, not in the plugin. It ended the trial with `kill -9 $BASHPID`, and the Mac's bash 3.2 has no `BASHPID`; `kill` printed its usage
and the trial went on to its end. So nothing was ended by force there, and what the plugin does then was not seen on a Mac. The other two forced ends passed there. The
limits said that all trials have to pass, and that no job is run again, so this stays a failed run. It could have been seen before: the new tests had run in the bash 5 of Linux
only, not on a Mac.

What follows: a second attempt, declared as one, with its own number. The plugin's change stays the same byte for byte; only the test ends the trial in another way.
