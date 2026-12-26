# Experiment 327: A program that is stopped on Windows is no longer waited for five minutes

**Released in 0.2.138.** The plan came to `main` as `0d1b2b2f`, before the count, then in `dev/drafts/stop-late/plan.md`. Its scripts and the patch now lie in `E327-set/`, as they were; where they name a path, it is the old one.

It goes to `main` before the deciding run, which is judged once. The looks below are not that run. The change is `variant.patch` in this folder, against ffead965, the join of 0.2.138 as it stood
(0.2.137 with 312, 313, 317 and 319). It touches `plugin/hooks/lib/stop.sh` and three checks. 326 is apart from it: neither rests on the other.

## What was wrong

`win_stop` ends a job in Git Bash and what it started: it reads the list of programs once, and ends those. When a program is ended just while it starts another one, a half-started copy of it is left. It is
not in that list, and Git Bash's own numbers do not show it. It waits for its parent, which is gone, for five minutes, and whoever waits for the job waits as long. In 16 of 16 slow trials the wait stood at
this step for 300 seconds, and such a copy was alive (run 51852660698). That the five minutes are a limit in Git Bash itself was not looked up in its source.

## The change

After the stop the list is read again, up to five times, until nothing new is found. Ended is only a program whose parent was ended by this very stop, and which began after that parent did and before Windows' own
time for the parent's end. Windows does not give a number to another program for as long as somebody holds a handle to the ended one. The script takes such a handle first, before it looks at the time the program began
and ends it, and keeps it until it is through. Without a handle, or when the program does not end within two seconds, that program is stopped as before and nothing is looked for below it. When the list cannot be read again,
nothing more is ended.

The first form of this change only claimed that. The review for the release found it: in Windows PowerShell 5.1 the script held none of 40 numbers, and 96 of 1,500 new programs got one of them; with the handle taken
first it was 40 of 40 and 0 of 1,500 (run 51860113275). A stranger that got such a number within about 2 ms, and started a program of its own in that time, would have had that one ended. Nobody saw it happen.

As before, when the list cannot be read at all, Git Bash's own numbers of the job, read anew, are ended with `taskkill`; that way is not changed, and it can still leave a half-started copy.

## Seen before the plan (looks, not counted)

- Trials that are given up, four machines, by turns (run 51854157065): 26 of 358 took over 30 seconds with the join, 0 of 355 with the change. The folder of row 85 was left in 13 and in 8: that is another fault.
- Strangers, final form of the change and of the probe (runs 51863455586 and 51866254747): 40 stops, 0 of the strangers ended; 1,151 of 4,870 that began beside a stop did so in a number that a job had had before. With the gap
  made larger, 17 ended in 40 stops, and 47 strangers got a number of the very job that was being stopped; with the careless stop, 19 in 10. Before that the probe did not show the gap in two tries (runs 51860565880 and
  51861886656): the job had too few programs, so few numbers were freed. A careless stop 40 times was not through after 25 minutes; so it is 10 times here. With the stop as it is in the join and the first form of the probe:
  15 stops, 0 ended, 2 over 30 seconds.
- The other places that stop a program, 40 times each (same run): the update of the team's notes from a remote that never answers, 0 over 30 seconds before and now; the sync's stop of a job that waits, 0 and 0;
  the sync's stop of a job that starts programs all the time, 3 before and 0 now (the ones with the change again in run 51857535436, all 0). So the sync can wait like this only when what it stops is just starting something; it was not seen in real use.

- The final form of the change (runs 51860565880 and 51861886656): none of 368 trials took over 30 seconds, `network.py` 0 of 120, and all 69 checks of `test_team.py` pass on Windows. One of them ends ten real
  programs and asks Windows whether their numbers are still held; others play the list with a program that gives no handle and with one that does not end.
- The new check in `test_try.py` passes with the first form (run 51858808899, 199 of 199) and fails without the change, alone.
- What the second look at the list costs was not measured before this plan; limit 3 judges it.

## The count

`run.yml`, on the branch `ci/stop-late-327`, on GitHub's Windows machines. A job that ends by a fault of the machine, before it has measured anything, is run again; nothing else is.

- `look_wait.py --judge`: 300 trials whose copy takes too long with each of the two, by turns, 75 on each of four machines.
- `strangers.py`: 400 stops, 100 on each of four machines, of a job with thirty programs that wait and one that starts programs all the time. Beside it: at least 140 programs whose own parent ended before; programs that begin
  while the stop runs, about 25 a second, and start one of their own at once; and three other Git Bash windows that start programs all the time. After each stop it is asked whether all of them are there still, or ended by
  themselves. Then two faults put in on purpose: `--careless`, 10 stops, does not look at when a program began; `--gap`, 40 stops, lets go of the numbers and does not ask when their programs ended.
- `network.py`: the team's update and the sync's stop, 40 times each, with the change.
- Every script check, with the change (`checks.yml` on the same branch).

## What follows, fixed beforehand

It is released when all of these hold, and otherwise stays out:

1. none of the 300 trials with the change takes over 30 seconds, and at least one with the join does; if none does, the run did not put the repair to the test, and the limit does not hold;
2. **no stranger is ended in the 400 stops, not one**, and each of the two faults put in on purpose ends at least one. If one of the two ends none, or its job breaks off, the danger was not put to the test, and the limit does
   not hold. How many strangers got a number of one of the job's programs is told and not judged;
3. a trial takes at most 1 second longer at the median, on each machine;
4. none of the 120 stops of `network.py` takes over 30 seconds, and all end as they should;
5. every script check passes on all of GitHub's machines. Only the number of checks in the changelog may be off: it is written at the release.

## What it cannot show

- Whether a real sync or a real update of the team's notes has ever waited like this.
- A Windows laptop with a virus scanner or with rules of a company. Where Windows does not let the list be read, it stays as it was.
- A program that Windows starts in the place of the parent, so that another parent is named for it, is not found.

## Result (2026-12-26, run 51867784045, commit 81fbd79b on `ci/stop-late-327`)

**It passed: all five limits hold.** None of the eleven jobs was run again.

1. Holds: of 300 trials with the change none took over 30 seconds, the longest 5.4; with the join 28 of 300 did (8, 7, 5 and 8 of 75), about 302 seconds each.
2. Holds: no stranger was ended in 400 stops. 47,304 began beside a stop, 19,651 of them in a number that a job had had before, 9 in one of the job that was being stopped; 541 times the ended parent of a stranger had had the
   number of a program of the job. The two faults put in on purpose were seen: the careless stop ended 3 strangers in 10 stops, the one with the gap 65 in 40.
3. Holds: at the median 1.38, 1.42, 1.85 and 1.52 seconds, against 1.48, 1.31, 1.75 and 1.47 with the join; at most 0.11 longer.
4. Holds: 0 of 120 over 30 seconds, and all ended as they should.
5. Holds: 60 of 61 jobs of the script checks passed (run 51867784005). The one that failed is the number of checks in the changelog, 1,540 written and 1,539 run.

**Seen beside it, and not judged by a limit:** on one of the four machines for strangers 31 of 100 stops took over 30 seconds, on another 1, on two none. That time holds everything: thirty programs that begin, up to twenty-five
strangers a second beside them, the stop and the wait. The run did not write down which part it was. The whole job took 50 minutes for 100 stops, so most of them cannot have been waits of five minutes, but single ones cannot be ruled out.
The job with the gap had 13 of 40 over 30 seconds as well; up to 15 seconds of each are the pauses that `--gap` puts in on purpose.

**The looks at that afterwards:** the time goes into the stop itself, and it is the change and the load of the test together.
- With the parts written down (run 51875797795, five machines, 300 stops) 1 stop took over 30 seconds, 28 of its 31 in `win_stop`. The wait after the stop was 0.0 seconds each time, so none was the wait of five minutes.
- The old and the new stop in turn on the same machine (`look_load.py`, run 51878270992, three machines, 20 stops each). Seconds in PowerShell at the median, the rest is next to nothing:

| machine | nothing beside it, old | new | the crowd of the test beside it, old | new |
|---|---|---|---|---|
| 1 | 0.5 | 0.6 | 4.8 | 8.9 |
| 2 | 0.5 | 0.6 | 4.3 | 7.0 |
| 3 | 0.4 | 0.5 | 2.5 | 4.8 |

So the change costs about 0.1 seconds on a quiet machine and about twice the time under that crowd, because it reads the list of programs again. The longest new stop took 10.3 seconds there. After the old stop the plugin waited
five minutes in 22 of 120, after the new one in 0 of 120. The 31 of 100 did not come back in these looks, so why that one machine was slower still is not known.

The folder of row 85 stayed behind in 3 of 300 trials with the change and 6 of 300 with the join. This change was not made for that; 326 has the repair.
