# Experiment 268: a notes file in use on Windows without Git Bash, second attempt

**Counted:** r is `ab9bee51` (0.2.133), v is `dc652615` (branch `side/stack-134`, one commit per change). The change is the one the plan below describes as `434ef4d2` to `e6a45525`, applied to 0.2.133. Paths under `dev/drafts/file-in-use/` are paths of the draft; the same files lie here in `E268-set/`, and what changes in `E268-variant.patch`. `e259b` in the names of jobs means this experiment. No seed of the count (8611 to 8618) has been used. If it fails, the change is not released; experiment 269 stands on it but touches other parts, and its sessions run on a Mac, where nothing of this change is run. Then 269's change is released only after all script checks on a state without this one.

Written on 2026-12-23, before its counted run, on 434ef4d2 (`side/base-133i`). `e259b` in the names is a stand-in: the session that counts gives the number.

**This is a second attempt.** The first one failed: experiment 259 on 2026-12-23, seeds 8571 to 8573 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51245053330)). Condition 1 did not hold: with PowerShell 5.1, seed 8573, 2 of 3,600 saves in v were refused with "Not saved: another session is writing notes and did not finish. Try again." No save was lost, and conditions 2 to 5 held. The change was left out of 0.2.133.
What is different now: the lock has a queue. The conditions 1 to 5 are the ones of the first attempt, on more saves; condition 6 is new. No seed is used twice.

## Question

A check with five sessions that save at once failed on GitHub: four saved, the fifth said "Nothing changed: ... The process cannot access the file". Who holds the file, and does the repair end it without a wrong answer, and without a session that is left waiting?

## Who holds it (r alone and r against v, seeds 71 to 77, Windows Server 2025, PowerShell 5.1 and 7)

- **Another session of ours that is replacing the note.** Before it takes the lock, `note` looks at the file once to see whether it is the plugin's. In 6,600 saves by five processes side by side 13 failed. In 10 of them that look and the replacing by another process overlapped (error 32, in use), in 2 too, but the file was gone for an instant (error 2). The last one is the next point.
- **The lock itself had a hole.** A waiting session sees the lock, its owner gives it back, and Windows then answers the question for its age with the year 1601. So it counted as an old one, and the lock that a third session had just taken was deleted. With the lock alone, eight processes, 20 seconds: two at once 20 times in 6,821.
  It also explains one save in a trial that was answered with "Saved" and was not there; that one was not caught in the act.
- **Not the virus scanner there:** its real-time part is off on GitHub's machines. On an ordinary computer it may hold a file too; that was not seen. In 3 of the saves with the repair, something that was not one of ours held the note for a moment while it was replaced.

## Why a session was refused in the first attempt

Measured with `holders.py` on the version that failed (5212a981), PowerShell 5.1, seeds 100 to 1617: 16 machines, 172,800 saves, each time the lock was taken or given back noted with the machine's clock ([run](https://github.com/koenrohrer/self-improve/actions/runs/51252642475)). 9 saves were refused.

| seed | waited | turns the others took meanwhile | most by one of them | longest single hold |
|---|---|---|---|---|
| 1309 | 7.9 s | 11 | 4 | 1.2 s |
| 1301 | 7.9 s | 17 | 7 | 1.9 s |
| 1301 | 7.7 s | 6 | 3 | 1.9 s |
| 1309 | 7.5 s | 7 | 3 | 1.6 s |
| 1411 | 7.5 s | 21 | 6 | 0.7 s |
| 1411 | 7.5 s | 18 | 8 | 0.8 s |
| 1309 | 7.5 s | 14 | 5 | 1.0 s |
| 1015 | 7.5 s | 22 | 7 | 1.6 s |
| 1411 | 7.3 s | 11 | 4 | 1.3 s |

- **Nobody held the lock for the whole time.** The longest single hold was at most a quarter of the wait.
- **The session was left out.** The lock is held about nine tenths of the time when five save without a pause, and whoever happens to look in a free moment gets it. In these nine cases one of the others came back 3 to 8 times while one waited.
- **And the disk was slow for a spell.** A save normally holds the lock for 0.06 s, here often for 0.3 to 1.9 s, always while a file was being replaced. That is why it happens on some machines only: 9 refusals in 4 of 288 rounds. It fits the 87 seconds of the failed round.
- Each alone is harmless: in the same data, four holds in a row took 5.6 s at most, under the limit of about 7.5.

## Arms

- **r:** 434ef4d2, the joint state without this change. **v:** e6a45525 on `side/file-in-use-2`: `win/si.ps1` and `win/secret-guard.ps1`.
- **New: a queue for the lock.** A session first takes a place in a queue that Windows keeps (a named mutex), and only the first one looks for the lock file. So each of the others goes first once at most. The file stays the lock, for the bash script too. When a session is stopped in its turn, Windows gives the turn to the next.
- **The waiting time changed as well:** up to 15 s in the queue, and then up to 7.5 s for the file, as in the first attempt. Why: with the queue and the old limit for both together, 0 of 172,800 were refused, but the longest wait was 6.5 s, all of it four slow holds in a row. In the queue there are only sessions that are alive.
- As in the first attempt: every read and write of a note, the history, the log, the settings, the list of repos and a session's pause waits for up to about 2 seconds when the file is in use or gone for an instant. A lock that was just given back is not an old one. If the note is written and the history or the log is not, the answer says so. The guard counts settings that it cannot read as ask mode.

## Seen before the plan

**In the first attempt** (seeds 74 to 80, r and v as they were then):

| | r | v |
|---|---|---|
| saves by five processes that failed (seeds 74 to 77) | 10 of 4,800 | 0 of 4,800 |
| two sessions in the lock at once (76, 77) | 20 of 6,821 | 0 of 6,645 |
| said "Saved", not there | 0 of 4,800 | 1 of 2,400 before the repair of the lock, 0 of 2,400 after it |
| held for 0 to 5 s: said "Nothing changed", but it was | in every late case of 3 of 6 ways | 0 |

**Now, the queue** (`holders.py`, the same 16 seeds, PowerShell 5.1):

| | first attempt's v | with the queue, 7.5 s in all | v |
|---|---|---|---|
| refused | 9 of 172,800 | 0 of 172,800 | 0 of 172,800 |
| longest wait | 7.8 s, then refused | 6.5 s | 7.9 s |
| turns of one other while a session waited 3 s or more | up to 19 | 1 | 1 |
| | [run](https://github.com/koenrohrer/self-improve/actions/runs/51252642475) | [run](https://github.com/koenrohrer/self-improve/actions/runs/51257705313) | [run](https://github.com/koenrohrer/self-improve/actions/runs/51263835894) |

In the last of these runs the disk stood still for 7.7 seconds once (the plain write of a small file by another program took 6.4 seconds then). Four sessions waited 7.8 to 7.9 seconds and were saved; with the old limit they would have been refused. So a hold of several seconds does happen, but it was not what refused the nine.

**Trial of the count itself** ([run](https://github.com/koenrohrer/self-improve/actions/runs/51260717206)), seeds 8601 to 8608, with this `run.yml` and `judge.py` and all script checks: all six conditions held.

| | r | v |
|---|---|---|
| PowerShell 5.1: saves not made | 63 of 19,200 | 0 of 19,200 |
| PowerShell 7: saves not made | 62 of 19,200 | 0 of 19,200 |
| said "Saved", not there | 7 of 38,400 | 0 of 38,400 |
| slow disk: saves not made | 294 of 1,920, 288 of them left out | 0 of 1,920 |
| two in the lock at once | 155 of 27,925 | 0 of 23,651 |

600 saves took 20 to 83 seconds in v (middle 31) and 25 to 63 in r (middle 39). The judge was tried on 386 damaged copies of these logs and said NO each time.

**Git Bash** (seeds 78 to 80), not changed: 450 saves by five sessions, none refused, none lost. When another program holds the note or the notes page, it says that it could not be written, and nothing is lost: 366 and 366 tries, let go at 61 different times. It does not wait. When the history or the log is held, it says "Saved" and not that undo or the log does not know it.
**The notes page** exists with bash only.

## Counting

`probe.py <plugin of r> <plugin of v>` with SEED 8611 to 8618, a machine for each seed and PowerShell, ROUNDS 120, TIMES_ALL 4. On GitHub's Windows Server 2025 only. No model, no account. That is 19,200 saves by five sessions for each arm and PowerShell, against 1,800 in the first attempt. `run.yml` holds the job, `judge.py <folder>` reads the logs, those of `checks.yml` too, and applies the conditions below.
New in the probe is the part `slow`: the same five sessions, 24 saves each, and every one keeps the lock 0.8 seconds longer, as on a machine with a slow disk. So the count does not depend on GitHub giving it such a machine.

## What follows, fixed beforehand

**Released in the version after 0.2.133** if all of these hold, over all seeds together:
1. v: every save by the five processes is answered with "Saved" and is there;
2. v: never two in the lock at once; r: at least once, otherwise the hole is not the one above;
3. v: in `held` no answer begins with "SAID" or "OLD", and nothing is lost;
4. v: a file let go within 1.5 seconds: the save is whole;
5. every script check passes, but for `docs` over the release texts;
6. with the slow disk, v: every save is answered with "Saved" and is there; r: at least one is refused with "another session is writing notes", otherwise the part does not show the fault.
How many saves fail in r is reported, not judged.

## What this cannot show

- A disk so slow that four saves take more than 15 seconds: the fifth session is refused then. The same with many more than five sessions.
- **With Git Bash there is no queue**, and a session there and one without it are not in line with each other: they share the lock file only. Not tried here.
- Sessions that run as different Windows users or with different rights may have no common queue. Then the file alone decides, as in the first attempt. Not tried.
- Windows does not promise the order of its queue. In what was measured it was kept.
- A lock file left by a session that was stopped: the next one waits 7.5 seconds and is refused, for a minute, as before; a session behind it in the queue waits longer than before until it is told.
- A file that stays in use for longer than about two seconds: the save is refused, or says what is missing.
- How often this happens on an ordinary computer. Five sessions that save without a pause are not one.
- Two sessions that take over a lock older than a minute in the same instant, after a crash. The code allows it; not tried.
- A hook that waits: a guard with several files in use could reach its own limit of 7 seconds. It then refuses.

## Result

The second attempt of experiment 259, counted on 2026-12-23 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51277374080)), judged once with `judge.py`:

```
condition 1: yes, saves that failed in v 0 of 38400, in r 107 of 38400 (reported)
condition 2: yes, two at once in v 0 of 23887, in r 201 of 27032
condition 3: yes, saved, all there 662, refused, nothing changed 201, changed and said so 193
condition 4: yes, whole saves of 11: 6 to 9
condition 5: yes, 49 of 49 jobs
condition 6: yes, with a slow disk failed in v 0 of 1920, in r 274 of 1920, 269 of them left out
ALL HOLD
```

Released in 0.2.134.
