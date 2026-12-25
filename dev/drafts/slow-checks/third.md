# Experiment 326: the third attempt at the same speed-up

This is the third attempt at what 308 (`plan.md`) and 322 (`second.md`) tried. Both failed at condition 4: 308 by a fault of its test on the Mac, 322 because a trial that was given up on
Windows left its throwaway folder. Those results stand. All of it is run again, and only this run is judged. Limits 1 to 4 are unchanged, and a fifth is added. **If this one fails too, the
speed-up is dropped, and the folder (row 85) is repaired on its own.**

- **The change:** `third.patch`, against ffead965, the join of 0.2.138 as it stood (0.2.137 with 312, 313, 317 and 319). It is the patch of 322 and one repair: `try_clean` asks again for up to two
  seconds when a throwaway folder cannot be taken away at once. If the join changes before the run, the patch is made again on the new join, and that is written here before the run.
- **The test's change:** one new check: a folder that something has open twice is gone at the third asking, and one that stays open is given up after 11.
- **Counting:** as in `second.md`: the times of the two large checks and a small call against 0.2.136 and the join, by turns; every check of the guard; every check of a trial; the comparison of
  12,000 made-up texts, now of the join against the change, with seeds 7 to 9. New: `look_left.py --judge`, 300 trials with each plugin, by turns, on four Windows machines (75 each), whose
  copy takes too long. The run is `third.yml`, on the branch `ci/slow-checks-326`. A job that ends by a fault of the machine, before it has measured anything, is run again; nothing else is.

## The number of tries, fixed beforehand

In the look before this plan the released plugin left the folder in 9 of 132 tries, and the one of 322 in 2 of 130. If a plugin without the repair left it only as seldom as the lower of the two, in
1.5 of 100, 300 tries would all be clean in 1 of 100 runs; at 9 in 132 practically never. With 130 tries, as in the look, it would have been 1 in 7.

## Seen before the plan (looks, not counted)

- Without the join: 0.2.137 left the folder in 24 of 216 tries, 18 of them on one machine, the repair in 0 of 215 (run 51849079576). On the join ffead965: 7 of 140 and 0 of 138 (run 51850451374).
- **A fault that this does not repair:** in the second look 16 of the 278 trials took about 302 seconds in place of about 3: 9 of 140 with the join, 7 of 138 with the change. All of that time went by in the trial itself,
  and the answer was right in the end. It is older than this change, its cause is not known, and no limit here judges it. It makes the run longer, so the jobs that count folders may take 90 minutes.

## What follows, fixed beforehand

It is released when all of these hold, and otherwise stays out:

1. the median of each large check is at most 0.75 of that of 0.2.136 on Windows and on macOS;
2. no made-up text gets another answer in the comparison, and no check of the guard fails;
3. a small call takes no more than 5 ms longer at the median than with either of the others, on every system;
4. each trial that is ended by force says so and keeps no skill, and no other check of a trial fails;
5. the change leaves no folder in 300 trials, and the join leaves at least one in its 300; if it leaves none, the run did not put the repair to the test, and the limit does not hold.

## What it cannot show

- The comparison of the texts is not made in Git Bash.
- Row 75: why a trial once ended without a word is still not known. The change only names it.
- PowerShell without Git Bash has a trial of its own, which this does not touch.
- Whether a folder is left when a very large copy goes on for longer than two seconds after it was stopped: the project here is 600 KB, with the time limit set to nothing.
