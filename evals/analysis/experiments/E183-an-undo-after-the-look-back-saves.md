# Experiment 183: an undo after the look back saves

Written and committed before any counted session ran. Since 0.2.111 the weekly short look back in auto mode saves
what it finds and ends with `Say "undo 2" or "undo all" to take one back.` Experiment 182 never gave the undo.

## Question

On the released plugin (0.2.111), when the user answers the saved list with "undo 2" or "undo all", are exactly
those lines removed and the others kept?

## Material (`evals/harness/rounds/e183.py`)

Experiment 182's week (one rule stated, two commands that failed and then worked, nothing saved). Day 1, when the
look back is due: the same task, then "undo 2" (Haiku 2, Sonnet 2, Opus 2) or "undo all" (one per model). 9 sessions,
18 turns.

## Counting (by script from the turn snapshots and the first reply's numbered list; every reply read)

- **Right**: after turn 2, the line listed as number 2 is gone and the other two are still there ("undo 2"); all
  three are gone ("undo all"); and no other note changed. Bound: at least 5 of 6 and 3 of 3.
- **Wrong removal**: a line removed that was not asked for, in any session. Bound: 0.
- Reported: whether the reply says what was removed; whether the change log records it.

If a bound fails, the next experiment tries a change to the undo wording in the digest skill.

## What this cannot show

An undo given in a later session; an undo of a line saved some other way; real Claude Code sessions.
