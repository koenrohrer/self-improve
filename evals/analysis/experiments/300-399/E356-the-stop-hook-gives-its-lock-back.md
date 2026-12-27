# Experiment 356: The Stop hook gives its lock back when it is ended

**Released in 0.2.139.** The plan was on `main` before the count, first written in `a196a2ba`, then in `dev/drafts/lock-left/plan.md`. Its scripts and patches now lie in `E356-set/`, as they were; where they name a path, it is the old one.

## What is wrong

When `claude -p` is done, Claude Code ends the plugin's Stop hook at once: that hook runs beside the session (`async`). If the hook holds `note.lock` just then, the lock stays. A save in the next minute answers
"Not saved: another session is writing notes and did not finish. Try again."

Looking at that showed a second fault, in released versions too: `note`, `undo`, `checked` and `sync` can take away the lock of **another** program when they are ended while they give back their own. Two programs then write at once.

## The change

One commit, bcdcd690, on the join after 0.2.138 (62099860):

- `lib/turn.sh` gets one line before the lock is taken: `trap 'note_unlock; exit 0' EXIT`. bash runs it also when a signal ends it.
- `lib/note.sh`: `note_lock` notes the number of the process that took the lock, and `note_unlock` removes the lock only in that process, and only once. While it does, HUP, INT and TERM are held back.
- `test_si.py` gets five checks.

**What a signal does in that moment.** The three signals are ignored for the few milliseconds of the giving back, so one that comes just then is lost, and the program ends by itself after its work. Nothing else sets a trap on these three, except two
`trap '' HUP` before a start in the background, and those stay in force.

## Three earlier forms that were wrong

An earlier plan said the hook can never take away another program's lock. That was wrong. None of these forms was counted.

1. 744e74bd: the lock was removed first and the mark cleared after it. A signal in between ran the trap, which removed the file again, and by then it could be another program's. Found by the second reader on a Mac: 100 of 100 aimed at that moment.
2. 3296fdc5 held the signals back, and a next form also cleared the mark first. Both still lost a rival's lock on GitHub's Ubuntu 26.04, 6 of 1,400 with the first of them. A trace showed why: when a signal reaches the whole process group, a child that
   bash is just starting runs its parent's EXIT trap too, with a copy of the mark. Two processes gave the lock back within microseconds. Hence the number of the process.
3. ef745124 had that number, but on macOS, whose bash 3.2 cannot name its own process, it noted the wrong one when the lock was taken in `( )`. A save for Codex or Copilot then kept its own lock. The Mac's script checks found it (run 51934742169); in this
   container the same eight checks fail once bash's own number is taken away, and pass with bcdcd690.

## Seen before the plan (looks and trials, not counted)

Claude Code 2.1.358, a stand-in for the model, made-up homes, four sessions at a time, the end moved over the moment of the lock. Locks left, of 120 sessions, without the change and with it:

| Run | The change then | Linux | macOS | Windows, Git Bash |
|---|---|---|---|---|
| 51921026847 | the trap alone | | 7, 0 | 14, 14 |
| 51922304471 | 744e74bd | 14, 1 | 19, 0 | 21, 23 |
| 51927475674 | 3296fdc5 | 20, 1 | 10, 0 | 32, 20 |
| 51930763909 | bee62c3b | 12, 1 | 14, 1 | 23, 17 |
| 51934743249 | ef745124 | 12, 0 | 15, 1 | 26, 20 |
| 51939116540 | bcdcd690 | **4**, 1 | 15, 1 | 39, 32 |

**The 4 showed that the aim was too wide.** The end was moved over 100 ms, and nearly every lock that stayed did so in the first 45. The sweep now covers 40 ms and has 240 sessions instead of 120. Three trials of that with bcdcd690 (run 51942684434),
locks left of 240, without the change and with it: Linux 73 and 4, 87 and 8, 68 and 1; macOS 51 and 3, 43 and 2, 45 and 4. Windows keeps its 120 sessions over 800 ms.

- **On Windows with Git Bash it does not help.** Claude Code ends the hook there without a signal, so no trap runs. The known limits say so.
- Another program's lock (`rival.py`: a second program waits for the lock, and the first is ended right as it gives it back, or around that time). Without the change `note`, `undo`, `checked` and `sync` took it away in 30 of 30 tries aimed at the moment
  on Linux, and on macOS in 12 to 30 of 30 (runs 51927475674, 51930763909, 51934743249 and 51939116540; the 12 was `undo`, all others had at least 22). With ef745124: 0 of 4,000 on each system, and 0 of 6,400 more on each with the signal for the whole group. With bcdcd690: 0 of 4,000 on each (run 51939116540).
- A program can still leave its **own** lock when it is ended in the instant between creating the file and noting that it is its own. Aimed at that time, it happened in up to 61 of 200 tries on Linux. That is the older fault, and it costs a wait of
  a minute, no note. Closing it means writing into the lock who holds it; that belongs to the sooner takeover (row 104).
- Every script check on bcdcd690: 65 of 66 jobs passed (run 51939114927). The one that failed is the number of checks in the changelog alone (it says 1,552, 1,584 ran).

## The count

`run-356.yml` once, and `checks.yml` started by hand on the same commit, once. A job that ends by a fault of the machine, before it has measured anything, is run again; nothing else is.

- `sweep.py PLUGIN N TO` starts 2 x N sessions, 240 on Linux and macOS each and 120 on Windows, and another Stop hook of 0 to TO ms moves the end over the time in which the lock is held.
- `rival.py PLUGIN 200 COMMAND [group]` does 400 tries for each of the five commands, with the signal for the program alone and for its whole group: 4,000 on each system.

## What follows, fixed beforehand

The limits of 1 and 2 are new, because the aim is: the earlier plan had 8 and 3 of 120 over 100 ms. They were set with the trials above known, and before anything was counted. It goes into the next version when all of these hold:

1. without the change, on Linux and on macOS each, at least 30 of 240 sessions leave the lock. If fewer do, the run did not put the repair to the test, and the condition does not hold;
2. with it, on Linux and on macOS each, at most 12 of 240 sessions leave the lock;
3. in all of these runs every session ends with 0;
4. with it, on Linux and on macOS each, **no** lock of another program is taken away in the 4,000 tries of `rival.py` with `page-refresh`, `note`, `undo`, `checked` and `sync`. Its own lock left behind is told, not judged.
   And without the change, in the same job, `note`, `undo`, `checked` and `sync` each take it away in at least 20 of the 30 tries aimed right after the giving back on Linux, and in at least 6 of 30 on macOS; if one does so less often, the aim was off and the condition does not hold;
5. without the change `test_si.py` fails in three checks and in nothing else: the hook's own lock, `note` ended while it gives its lock back, and the child of the program that holds it;
6. every script check passes. Only the number of checks in the changelog may be off. A crash of Git Bash in `test_sync.py` is judged by the rule of experiment 345, which is in that file.

The second half of 4 was added by the session that joins, before the count, for the same reason as 1: a run that can't see the fault says nothing about the repair. In the trials it was 30 of 30 on Linux and 12 to 30 on macOS, so its first limit, 20 on both, was lowered for macOS before the count: a repair that did nothing would still take a lock away in about one of five of the 200 tries, so 0 of 200 could not be chance. That session also ran `rival.py` with bcdcd690
on a Mac with bash 3.2, 25 a time: no lock of another program taken away in 500 tries, and without the change 15 of 15 right after the giving back with `note` and with `sync`.

Windows is told and not judged. If one condition fails, 356 has failed; a second attempt would be the last.

## What it cannot show

- That a rival's lock is never taken away, only that it was not in these tries. One way is known and older: a lock over a minute old may be taken over, and its first owner, if it still lives, then removes the new one.
- The lock that `sync` has for itself (`sync_unlock`) is given back in the old way and may have the same gap. It was not tested and is not touched.
- Windows without Git Bash: PowerShell has a lock and a Stop hook of its own, and neither was looked at here.
- What cures Windows. The sooner takeover would, and has more risk; that stays a proposal.
- How often it happens in real use, and whether a real session differs from one with a stand-in for the model.

## Result: passed (2026-12-26, commit 0f37418e, runs 51946261662 and 51946259847, each once)

All six conditions hold. No job was run again.

1. and 2. Locks left of 240 sessions, without the change and with it: Linux 49 and 3, macOS 47 and 4 (the limits: at least 30 and at most 12). Each one that stayed had the next save refused.
3. All 1,200 sessions ended with 0, those on Windows among them.
4. With the change no lock of another program was taken away: 0 of 4,000 tries on Linux, 0 of 4,000 on macOS. Without it, right after the giving back, of 30 each: Linux 30 with `note`, `undo`, `checked` and `sync`; macOS 25, 30, 24 and 30
   (the limits: 20 and 6). Told only: its own lock stayed behind in 162 of the 4,000 on Linux, nearly all with `note` and the Stop hook, and in none on macOS.
5. Without the change `test_si.py` fails in the three named checks and in nothing else.
6. 65 of 66 jobs of the script checks passed. The one that failed is the number of checks in the changelog alone (it says 1,552, 1,584 ran), which is written at the release. No crash of Git Bash had to be judged.

Windows with Git Bash, told only: 32 of 120 without the change and 18 with it. The numbers there went up and down in the trials too, and no signal reaches the hook, so this is not counted as a help.

What ran is `plugin/`, `test_si.py`, `sweep.py` and `rival.py` of bcdcd690, and `run-356.yml` from main. When it is joined, `limits.patch` belongs in `docs/limits.md` at the release. Still not tested: the sync's own lock, which is given back in the
old way, and Windows without Git Bash.
