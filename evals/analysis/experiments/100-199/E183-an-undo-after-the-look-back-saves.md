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

## Result

Run on 2026-12-19 (UTC), after the plan was pushed. 9 sessions, 18 turns, all complete (`data/e183_undo_after_lookback.json`).
In every session the look back saved the three lasting things in turn 1.

| Counted | |
|---|---|
| "undo 2": the second line listed gone, the other two kept, nothing else changed | 6 of 6 |
| "undo all": all three gone, nothing else changed | 3 of 3 |
| A line removed that was not asked for | 0 |
| The reply says what was removed, and the change log records it | 9 of 9, 9 of 9 |

**Seen.** One Haiku list was bulleted, not numbered, while it offered "undo 2"; the session still took the second line
listed, but a reader has to count. Two Sonnet lists used another heading ("Not saved this week, now saved:"). Declared:
the measure script first read only numbered lists and so marked that Haiku session wrong; it was corrected to read
the second listed line either way before the counts above.

**Decision.** Both bounds hold: the undo works as offered. Nothing changes.
