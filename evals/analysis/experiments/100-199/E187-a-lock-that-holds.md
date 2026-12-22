# Experiment 187: a note lock that holds on Ubuntu 26.04

Written and committed before the counted run. No sessions: script runs on GitHub's machines.

## Question

Sessions that save at the same moment take turns by a lock: a folder made with `mkdir`, which should fail when the folder exists.
Does a lock file that bash creates itself stop notes from being lost where that `mkdir` does not hold?

## What is already known

0.2.112 was run on Linux right after its release. 934 of 935 bookkeeping checks passed; in the last one six writers saved ten notes each and
59 of 60 were there. Diagnosis, on GitHub's machines (branch `ci/linux-checks`): each lost note had been answered with "Saved". In four runs on
Ubuntu 26.04, 0.2.111 lost 55 of 2,400 and 0.2.112 10 of 2,400; in a later run 14 and 12 of 2,400. On Ubuntu 24.04 neither lost any. The bare
lock without the plugin: `mkdir` of Ubuntu 26.04 (uutils 0.10.0) let two hold it at once 347 times in 3,000, GNU's
`mkdir` 0 in 3,000 on both systems. So the fault is seen, its cause is known, and the variant was written for it.

## The change (`E187-variant.patch`, branch `exp/e187-note-lock`, frozen)

The lock is a file that bash creates with `noclobber`, which asks the system for a new file or nothing; no program is started for it. It has the
name the folder had, so a session on an older version and one on this version still wait for each other. Waiting, giving up after
about six seconds and taking over a lock older than a minute stay as they are.

## Material (`E187-probe.py`, `E187-checks.yml`; checks from commit 7d0b5e0)

Arm r is 0.2.112, arm v the same with the patch. One trial: six writers save ten notes each to one file at once; every answer is kept and
compared with the file.

- Ubuntu 26.04: 160 trials an arm (four machines of 40), 9,600 notes.
- Controls: Ubuntu 24.04, 40 trials an arm; macOS 15, 40 trials of v.
- Both test files on v: Ubuntu 26.04, Ubuntu 24.04, macOS 15. New: one check with a `mkdir` that always says yes, which 0.2.112 fails. Changed
  openly: the limit for a 500 KB paste is 8 s under bash 3.2 (a slow macOS machine took 4.2 s; the hook's limit is 10 s), 3 s elsewhere as before.

## What follows, fixed beforehand

**Released as 0.2.113** if all hold:
1. In v no note is missing that was answered "Saved", on any system.
2. On Ubuntu 26.04 r has more trials with a lost note than v, by an exact one-sided test at p of 0.01 or less.
3. In v at most 1 in 1,000 notes is refused with "Not saved" (the lock must not cost saves).
4. The median time of a trial in v is at most 1.2 times that of r on Ubuntu 26.04.
5. Both test files pass in full on v on all three systems.

If any fails, nothing is released. If GitHub does not start or finish a job, that job is run again and the result says so.

## What this cannot show

How often real sessions save in the same instant (seldom: six writers without a pause is a stress case); Windows; network drives; a real
Claude Code session.

## Result

Run on 2026-12-21 on GitHub's machines after the plan was pushed, 17 jobs (`data/e187_note_lock.json`).

| Trials with a lost note, of notes answered "Saved" | r, 0.2.112 | v, the lock file |
|---|---|---|
| Ubuntu 26.04 (uutils `mkdir` 0.10.0) | 65 of 160 (152 of 9,600 notes) | 0 of 160 (0 of 9,600) |
| Ubuntu 24.04 (GNU `mkdir` 9.4) | 0 of 40 | 0 of 40 |
| macOS 15 | | 0 of 40 |

| | |
|---|---|
| 1. No note missing in v | holds, 0 of 14,400 |
| 2. More lossy trials in r on Ubuntu 26.04 | holds, exact one-sided p = 7e-24 |
| 3. Refused with "Not saved" in v | holds, 0 of 14,400 |
| 4. Median time of a trial, four machines each | holds: r 2.02 to 2.20 s, v 1.50 to 2.37 s |
| 5. Both test files in full on three systems | **fails**: on macOS 15 928 of 929, the cue's speed check took 80.2 ms where 80 is the limit |

The rest of 5: 936 of 936 on both Ubuntu versions, 216 of 216 guard checks on all three systems; on the user's Mac 929 of 929.

**Decision, by the rule above.** Not released, by condition 5.

**Declared.** The plan held a shared virtual machine to a speed limit, though such a machine had missed another one hours before. The check that missed does not
touch the lock. That is a fault of the design and not a reason to read the rule another way: the same frozen patch gets a second attempt,
experiment 188, whose rule says beforehand which machines decide the speed checks.
