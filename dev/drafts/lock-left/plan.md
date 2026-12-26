# Experiment 356: the Stop hook gives its lock back when it is ended (row 110)

## What is wrong

When `claude -p` is done, Claude Code ends the plugin's Stop hook at once: that hook runs beside the session (`async`). If the hook holds `note.lock` just then, the lock stays. A save in the next minute answers
"Not saved: another session is writing notes and did not finish. Try again."

## The change

One line in `plugin/hooks/lib/turn.sh`, set before the lock is taken: `trap 'note_unlock; exit 0' EXIT`. bash runs it also when it is ended by a signal. One commit, 744e74bd, on the join after 0.2.138 (39bc2091).

**It never takes away a lock that another program holds.** `note_unlock` removes the file only when this program has taken the lock itself (`NOTE_LOCKED=1`, set after the file was created and cleared when it is given back). While the hook
waits for another program's lock, that is not set. The one way left is older than this change: a lock over a minute old may be taken over, and its first owner, if it still lives, would then remove the new one. This hook is stopped after
20 seconds, so it does not get there. Two checks in `test_si.py` end the hook in the middle: once while it holds the lock (it has to be gone) and once while it waits for another's (it has to stay).

**It does not help on Windows with Git Bash.** There Claude Code ends the hook without a signal, so no trap runs. That was found in the look below. The change does no harm there, and the known limits will say that the fault stays.

## Seen before the plan (looks, not counted; Claude Code 2.1.358, a stand-in for the model, made-up homes, four sessions at a time, the end moved over the moment of the lock)

| | Locks left without the line | With it | How the hook is ended |
|---|---|---|---|
| Linux, in this container | 22 of 96 sessions | 0 of 96, and 0 of 72 on 744e74bd | SIGTERM |
| macOS (run 51921026847) | 7 of 120 | 0 of 120 | SIGTERM |
| Windows, Git Bash (same run) | 14 of 120 | 14 of 120 | no signal seen |

Every lock that stayed had the next save refused. Without the moved end it was 6 of 174 on Linux.

- Without the line `test_si.py` fails in the one new check for the hook's own lock and in no other (1,570 of 1,571).
- Every script check on 744e74bd: 60 of 61 jobs passed (run 51922033542). The one that failed is the number of checks in the changelog alone (it says 1,552, 1,573 ran).
- A trial of `run-356.yml`: it ran through on all systems (run 51922304471). Locks left without the line and with it: Linux 14 and 1 of 120, macOS 19 and 0, Windows 21 and 23.
- The one that stayed on Linux fits the instant between creating the file and noting that it is this program's own. That it was that instant is likely and not shown. Closing it would mean writing into the lock who holds it; that is more
  than this small repair, and belongs to the sooner takeover.

## The count

`run-356.yml` once, and `checks.yml` started by hand on the same commit, once. A job that ends by a fault of the machine, before it has measured anything, is run again; nothing else is. `sweep.py PLUGIN 60 TO` starts 120 sessions, and another
Stop hook of 0 to TO ms moves the end over the time in which the lock is held.

## What follows, fixed beforehand

It goes into the next version when all of these hold:

1. without the line, on Linux and on macOS each, at least 8 of 120 sessions leave the lock. If fewer do, the run did not put the repair to the test, and the limit does not hold;
2. with it, on Linux and on macOS each, at most 3 of 120 sessions leave the lock. It is not zero because of that one instant, which the trial met once in 240;
3. in all of these runs every session ends with 0;
4. without the line `test_si.py` fails for the hook's own lock and for nothing else;
5. every script check passes. Only the number of checks in the changelog may be off. A crash of Git Bash in `test_sync.py` is judged by the rule of experiment 345, which is in that file once 345 is joined; without it such a crash is a failure.

Windows is told and not judged.

## What it cannot show

- Windows without Git Bash: PowerShell has a lock and a Stop hook of its own, and neither was looked at here.
- What cures Windows. The sooner takeover (row 104) would, and has more risk; that stays a proposal.
- How often it happens in real use, and whether a real session differs from one with a stand-in for the model.
