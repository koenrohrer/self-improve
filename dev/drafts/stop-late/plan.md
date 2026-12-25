# Experiment 327, draft plan: a program that is stopped on Windows is no longer waited for five minutes (row 86)

It goes to `main` before the deciding run, which is judged once. The looks below are not that run. The change is `variant.patch` in this folder, against ffead965, the join of 0.2.138 as it stood
(0.2.137 with 312, 313, 317 and 319). It touches `plugin/hooks/lib/stop.sh` and three checks. 326 is apart from it: neither rests on the other.

## What was wrong

`win_stop` ends a job in Git Bash and what it started: it reads the list of programs once, and ends those. When a program is ended just while it starts another one, a half-started copy of it is left. It is
not in that list, and Git Bash's own numbers do not show it. It waits for its parent, which is gone, for five minutes, and whoever waits for the job waits as long. In 16 of 16 slow trials the wait stood at
this step for 300 seconds, and such a copy was alive (run 51852660698). That the five minutes are a limit in Git Bash itself was not looked up in its source.

## The change

After the stop the list is read again, up to five times, until nothing new is found. Ended is only a program whose parent was ended by this very stop, and which began after that parent did and before it was
ended. The numbers of the ended ones are held until the script is through, so that Windows cannot give them to another program meanwhile. When the list cannot be read again, nothing more is ended.
As before, when the list cannot be read at all, Git Bash's own numbers of the job, read anew, are ended with `taskkill`; that way is not changed, and it can still leave a half-started copy.

## Seen before the plan (looks, not counted)

- Trials that are given up, four machines, by turns (run 51854157065): 26 of 358 took over 30 seconds with the join, 0 of 355 with the change. The folder of row 85 was left in 13 and in 8: that is another fault.
- Strangers (runs 51856635829 and 51857535436): 80 stops, 0 wrong; 47 strangers began in a number that a job had had before. The same with a careless stop, which does not look at when a program began: 13 and 7 strangers
  ended in 40 stops each. So the probe can find it. With the stop as it is in the join: 15 stops, 0 wrong, 2 of them over 30 seconds.
- The other places that stop a program, 40 times each (same run): the update of the team's notes from a remote that never answers, 0 over 30 seconds before and now; the sync's stop of a job that waits, 0 and 0;
  the sync's stop of a job that starts programs all the time, 3 before and 0 now (the ones with the change again in run 51857535436, all 0). So the sync can wait like this only when what it stops is just starting something; it was not seen in real use.

- The new checks on Windows (run 51858808899): 67 of 67 in `test_team.py`, 199 of 199 in `test_try.py`; without the change the new one there fails, alone.
- What the second look at the list costs was not measured before this plan; limit 3 judges it.

## The count

`run.yml`, on the branch `ci/stop-late-327`, on GitHub's Windows machines. A job that ends by a fault of the machine, before it has measured anything, is run again; nothing else is.

- `look_wait.py --judge`: 300 trials whose copy takes too long with each of the two, by turns, 75 on each of four machines.
- `strangers.py`: 400 stops of a job that starts programs all the time, 100 on each of four machines. Beside it: at least 140 programs whose own parent ended before, programs that begin while the stop runs,
  and three other Git Bash windows that start programs all the time. After each stop it is asked whether all of them are there still. And once 40 stops with the careless one.
- `network.py`: the team's update and the sync's stop, 40 times each, with the change.
- Every script check, with the change (`checks.yml` on the same branch).

## What follows, fixed beforehand

It is released when all of these hold, and otherwise stays out:

1. none of the 300 trials with the change takes over 30 seconds, and at least one with the join does; if none does, the run did not put the repair to the test, and the limit does not hold;
2. **no stranger is ended in the 400 stops, not one.** At least 50 strangers in all began in a number that a job had had before, and the careless stop ends at least one. If one of these two is missed, the danger was not
   put to the test, and the limit does not hold. How often a stranger's ended parent had had the number of one of the job's programs is told and not judged: the probe sees only the numbers of the job's first programs;
3. a trial takes at most 1 second longer at the median, on each machine;
4. none of the 120 stops of `network.py` takes over 30 seconds, and all end as they should;
5. every script check passes on all of GitHub's machines. Only the number of checks in the changelog may be off: it is written at the release.

## What it cannot show

- Whether a real sync or a real update of the team's notes has ever waited like this.
- A Windows laptop with a virus scanner or with rules of a company. Where Windows does not let the list be read, it stays as it was.
- A program that Windows starts in the place of the parent, so that another parent is named for it, is not found.
