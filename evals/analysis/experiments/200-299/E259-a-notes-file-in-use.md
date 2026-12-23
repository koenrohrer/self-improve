# Experiment 259: a notes file that is in use on Windows without Git Bash

**Counted:** r is `cb14877f`, v is `5212a981` (branch `side/stack-133b`, one commit per change), run from the joint state `fc0400c1`. Paths under `dev/drafts/file-in-use/` are paths there; the same files lie here in `E259-set/`, and what changes from r to v in `E259-variant.patch`. Counted side by side with the other changes of 0.2.133.

Written on 2026-12-22, before the counted run, on 1bdfaf77 (the lock's two ways, `dev/drafts/lock-ways`). The commits of `side/stack-133` are counted, one per change of 0.2.133.

## Question

A check with five sessions that save at once failed on GitHub: four saved, the fifth said "Nothing changed: ... The process cannot access the file". Who holds the file, and does the repair end it without a wrong answer?

## Who holds it (r alone and r against v, seeds 71 to 77, Windows Server 2025, PowerShell 5.1 and 7)

- **Another session of ours that is replacing the note.** Before it takes the lock, `note` looks at the file once to see whether it is the plugin's. In 6,600 saves by five processes side by side 13 failed. In 10 of them that look and the replacing by another process overlapped (error 32, in use), in 2 too, but the file was gone for an instant (error 2). The last one is the next point.
- **The lock itself had a hole.** A waiting session sees the lock, its owner gives it back, and Windows then answers the question for its age with the year 1601. So it counted as an old one, and the lock that a third session had just taken was deleted. With the lock alone, eight processes, 20 seconds: two at once 20 times in 6,821.
  It also explains one save in a trial that was answered with "Saved" and was not there; that one was not caught in the act.
- **Not the virus scanner there:** its real-time part is off on GitHub's machines. On an ordinary computer it may hold a file too; that was not seen. In 3 of the saves with the repair, something that was not one of ours held the note for a moment while it was replaced.

## Arms

- **r:** cb14877f, with the changes of 0.2.133 up to the lock's two ways (258). **v:** 5212a981 on `side/stack-133b`, the commit behind it: `win/si.ps1` and `win/secret-guard.ps1`.
- Every read and write of a note, the history, the log, the settings, the list of repos and a session's pause waits for up to about 2 seconds, 50 thousandths at a time, when the file is in use or gone for an instant. `win/copilot.ps1` and `win/own.ps1` read notes with the same function.
- A lock that was just given back is not an old one. A session that waits for the lock looks every 25 thousandths of a second instead of every 100, for as long as before or a little longer.
- If the note is written and the history or the log is not, the answer says so. Before it said "Nothing changed".
- The guard took settings it could not read for "no ask mode", and skipped the lock on told lines. It waits, and then counts them as ask mode.

## Seen before the plan, r against v

| | r | v |
|---|---|---|
| saves by five processes that failed (seeds 74 to 77) | 10 of 4,800 | 0 of 4,800 |
| two sessions in the lock at once (76, 77) | 20 of 6,821 | 0 of 6,645 |
| said "Saved", not there | 0 of 4,800 | 1 of 2,400 before the repair of the lock, 0 of 2,400 after it |
| held for 0 to 5 s: said "Nothing changed", but it was | in every late case of 3 of 6 ways | 0 |

A save took as long as before: 600 took 28 to 72 seconds in both.

**First trial of the count itself** ([run](https://github.com/koenrohrer/self-improve/actions/runs/51228469000), seeds 8581 to 8583, `run.yml` and `judge.py`), with v as it was then (2e38a079): conditions 2 to 5 held, **condition 1 failed**.
- With PowerShell 5.1, 2 of the 3,600 saves in v were refused with "Not saved: another session is writing notes and did not finish. Try again." (r: 9 of 3,600 failed, for the reasons above). None was lost or answered wrongly. Two at once in the lock: r 74 of 10,017, v 0 of 9,900.
- **Why:** a waiting session looked at the lock 60 times, every 100 thousandths of a second. When four others save without a pause, it could be left out each time. [Measured](https://github.com/koenrohrer/self-improve/actions/runs/51233949171) with seeds 8591 to 8596: v refused 1 of 14,400, and the lock was then 24 thousandths of a second old, so nobody was stuck. The longest wait that succeeded was 5.7 seconds.
- **Repaired, and in v now (5212a981):** it looks every 25 thousandths, 240 times. The conditions stayed as they were.

**After the repair:** in the same measurement 0 of 14,400 saves were refused, the longest wait was 3.7 seconds, and never were two in the lock at once (0 of 17,940).
[The whole trial again](https://github.com/koenrohrer/self-improve/actions/runs/51235122023), seeds 8587 to 8589, on 2e38a079 with the repair as a patch, which is the plugin of 5212a981: conditions 1 to 4 held. v refused 0 of 3,600 saves, r 7; two at once in v 0 of 9,182, in r 41 of 11,263.
Condition 5 did not hold there: besides `docs`, `windows (check)` was red, over one time limit in `dev/test_team.py` (2.54 against 1.07 seconds). That test does not use a file that is changed here, and it passed in the two other runs of that evening. It was not repeated.

**Git Bash** (seeds 78 to 80), not changed: 450 saves by five sessions, none refused, none lost. When another program holds the note or the notes page, it says that it could not be written, and nothing is lost: 366 and 366 tries, let go at 61 different times. It does not wait. When the history or the log is held, it says "Saved" and not that undo or the log does not know it.
**The notes page** exists with bash only.

## Counting

`probe.py <plugin of r> <plugin of v>` with SEED 8571, 8572 and 8573, SHELLS "powershell pwsh", ROUNDS 120. On GitHub's Windows Server 2025 only, a machine for each PowerShell. No model, no account. `run.yml` holds the job, `judge.py <folder>` reads the logs, those of `checks.yml` too, and applies the conditions below.

## What follows, fixed beforehand

**Released in 0.2.133** if all of these hold, over the three seeds together:
1. v: every save by the five processes is answered with "Saved" and is there;
2. v: never two in the lock at once; r: at least once, otherwise the hole is not the one above;
3. v: in `held` no answer begins with "SAID" or "OLD", and nothing is lost;
4. v: a file let go within 1.5 seconds: the save is whole;
5. every script check passes, but for `docs` over the release texts.
How many saves fail in r is reported, not judged: it is a matter of luck.

## What this cannot show

- A file that stays in use for longer than about two seconds: the save is refused, or says what is missing.
- How often this happens on an ordinary computer. Five sessions that save without a pause are not one.
- Two sessions that take over a lock older than a minute in the same instant, after a crash. The code allows it; not tried.
- A hook that waits: a guard with several files in use could reach its own limit of 7 seconds. It then refuses.

## Result

Counted on 2026-12-22 and 2026-12-23 with the other changes of the version ([run](https://github.com/koenrohrer/self-improve/actions/runs/51245053330)), judged once with `judge.py`:

```
condition 1: NO, saves that failed in v 2 of 3600, in r 13 of 3600 (reported); 1 wrong: powershell 8573: 598 saved, 0 not there
condition 2: yes, two at once in v 0 of 10845, in r 35 of 10024
condition 3: yes, saved, all there 241, refused, nothing changed 79, changed and said so 76
condition 4: yes, whole saves of 11: 6 to 8
condition 5: yes, 46 of 46 jobs
FAILED: 1
```

Both refused saves came in one round of PowerShell 5.1 that took 87 seconds in place of 46 to 51. The same had failed the first trial, and a repair before this count made it rarer, not impossible. A new form is an experiment of its own. 260, 261 and 262 stood on this change in the run and are counted again as 263, 264 and 265.

Not released: condition 1 failed.
