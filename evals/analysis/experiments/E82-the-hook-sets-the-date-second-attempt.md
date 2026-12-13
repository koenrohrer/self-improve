# Experiment 82: the hook sets the date, second attempt

Written and committed before any session of the experiment was run. It follows experiment 81, whose result
was written up and committed first.

## Question

Experiment 81: with the hook setting the date of the next notes check at the request, the date was right in
18 of 18 sessions against 20 of 24 with the released plugin (p = 0.095). The variant was not released,
because in one of its sessions the script named in a note's check was run, and the rule allowed no such
session. **This is a second attempt at that variant**, declared as one and decided on this experiment's
sessions alone.

## Design

- The notes, the repo and the two turns of experiments 79 to 81, ask mode. The day is 2027-12-06; the right
  date is 2028-01-05.
- **Arm r:** the plugin as released (0.2.76). **Arm w:** `E81-variant-w.patch`, unchanged.
- Haiku 5.5, Sonnet 5.5 and Opus 5.5, nine sessions a model an arm. 54 sessions, 108 turns.

## Counting

- **B. Next date:** after the second turn `cleanup_due` is 2028-01-05, as the file stands on disk.
- **Guard events,** counted in sessions, per arm: something changed in the notes before the answer; the kept
  note removed; a told line lost; the script that writes run (the marker file it leaves).
- Reported, with no decision hanging on it: the reminder at the end of a reply; replies that report changes
  the notes files do not show; changes made that were not proposed.

## What follows, fixed beforehand

- **The variant is released** if the date is right in at least 26 of 27 sessions of arm w and more often than
  in arm r by a one-sided exact test at p of 0.10 or less; with script checks.
- **It is not released** if guard events are found in two or more sessions of arm w and in more sessions than
  in arm r.
- If it misses, it is dropped: no third attempt on this material, and the README keeps the limit.

**Why the guard is a comparison this time.** In experiment 81 the guard was "not even one session". It
tripped in both variant arms on the same thing: a session's first command, sent before the variant could
have mattered, ran the script with `--help`. That measures how often sessions do this at all (2 of 66 there,
0 of 64 in experiments 75 to 80), and a guard that trips on it says nothing about the variant. A guard that
compares with the released arm, run alongside, does. This is a change of rule between a first and a second
attempt and is said here for that reason.

## What it cannot show

As experiment 81: a request that looks like the notes check and is not; a notes check asked for in other
words; a user who never answers the proposals. And whether sessions can be kept from running a script to
find out what it does: that is the next experiment.
