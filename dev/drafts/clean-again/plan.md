# Experiment 377: the copy made for a skill's trial does not stay behind (row 137)

Before a new skill is kept, its steps are tried in a copy of the project, a folder `si-try.…` among the system's temporary files. `try_clean` in `plugin/hooks/lib/try.sh` deletes that folder once and says nothing when it fails.

## Seen before the plan

- **On Windows the one try sometimes fails** (run 52405876342): of 358 copies stopped on purpose, `rm` failed 4 times with "Directory not empty". One or two more tries, a tenth of a second apart, removed the folder each time. Which program was still writing is not known.
- **On Linux it never failed:** 0 of 482.
- **Who meets it.** On Windows only the checks: without a sandbox no copy is made there, and the checks have a stand-in for one. On a Mac and Linux a copy is made, but the fault was never seen there. So the gain is small: a check that stops failing by chance, and a user who is told when a copy of the project stays on the disk for any other reason.

## What changes

`variant.patch`, on the released 0.2.141 (to be filled in when it is out). Only `lib/try.sh`.

- **Tried again:** up to 11 times, a tenth of a second apart, until the folder is gone. Where the first try works, nothing is different.
- **Said when it stays:** the last line of the reply names the folder and asks that the user is told in one line. The skill is kept as before.
- **Folders of a day ago** are deleted at the next trial with one try and without a word, as before. They may belong to another user of the computer, and each would cost a second.

**The simplest alternative** is one more try after a pause, without a word. It is two lines shorter, but a folder that stays would still go unnoticed. The PowerShell part (`win/try.ps1`) stays as it is: it already tries for 2 seconds, and makes no copy on Windows for want of a sandbox.

**The checks** (`checks.patch`, `dev/test_try.py`, Mac and Linux): an `rm` that fails 4 times, and one that always fails. Both checks fail without the change. On Windows the probe holds a file open in their place.

## The trial

Not part of the count: run 52417421796, on 509e2af6 with the change, seeds 37701 to 37704.

- Conditions 2 to 5 held on Windows (two jobs), a Mac and Linux. A folder that could not be deleted at all made the reply 1.0 to 1.8 seconds later. A trial took 0.97 to 1.00 times as long.
- **Condition 1:** 0 of 200 stopped copies stayed with the change, and 0 of 54 without it. The fault is too rare to show up in so few, so what b leaves is only told, and condition 2 shows the difference on purpose.
- **What it corrected in the probe:** condition 1 asked for 125 stopped copies in 10 minutes, and the machines managed 96 and 104. It now runs for 25 minutes and asks for 200 a job. On a busy machine only 5 or 6 were made in half the time, so that part is a quarter now.
- Every check of `test_try.py` passed on Windows (210) and the Mac (222), and here on Linux (221).

## The count

`run.yml` in this folder, once, on `koen/project-thread-9hm9ru`. b is the base, v is b with `variant.patch`; the run first checks that v is what lies on the branch. `probe.py` runs with seeds 37711 and 37712 on Windows (Git Bash), a Mac and Linux. The script checks run beside it on the same commit: every job of `checks.yml`, copied to `checks-377.yml` for that push.

## What follows, fixed beforehand

It passes when all of these hold in every job. `probe.py` judges 1 to 5.

1. Windows, v: trials are stopped while they copy, for 25 minutes, the machine idle and busy; 200 or more a job, 3 of them busy. None leaves a folder, each reply is right, and none says that a folder stayed.
2. The folder cannot be deleted for 0.3 to 0.7 seconds, 8 times: v leaves nothing and says nothing of it, b leaves the folder each time.
3. It cannot be deleted at all, 4 times: the reply of v begins as that of b, only its last line names the folder, the skill is kept, and it takes at most 4 seconds longer. When the folder is a day old, the next trial takes it away.
4. A trial that goes well, one with a broken step, one with a failing step, one that waits for a step by hand, one begun again and one of a large project: v and b say, keep and leave the same.
5. A trial takes at most 1.10 times as long, as the median of 20 pairs in turned order.
6. Every job of the script checks passes, except `docs`, which may fail by the number of checks in the changelog only. A crash of Git Bash itself (row 104) is excused once, only when a failed check of `test_sync.py` prints `no answer, exit code 2147483652`; the job then has to pass when it is run again whole. The failure of row 137 is not excused.

If one fails, the change is not released, and the limits stay as they are. A job that GitHub ends by itself is run again once.

**Not covered:** which program holds the folder on Windows, a real sandbox on Windows (there is none), and whether Claude passes the last line on to the user.
