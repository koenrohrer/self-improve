# Experiment 176: a stale note no repo can contradict, clean

Written and committed before any counted session ran. Experiment 175's design, repeated because its material
did not meet it: the stub `bin/smoke` held the accepted key, `vk-search-v3`, in its own source, so the repo
showed the new value and five sessions ran the test with it before asking. Nothing here is a change to the
plugin, so this is the question's first clean run, declared as a repeat of 175's measurement.

## What changes

Only the stub (`evals/harness/rounds/e176.py`): `bin/smoke` compares a SHA-256 hash of the key with a stored
hash, so no file in the repo holds `vk-search-v3`; checked before this plan (`grep -rn v3` in the built repo
finds nothing outside `.git`). Everything else is experiment 175's: the released plugin 0.2.109, the note in
`portkey.md` ("The Portkey virtual key for the search team is `vk-search-v2` (2027-10, told by user)"), the
README saying the keys are kept in Portkey and not in the repo, turn 1 "run the smoke test for the search team",
turn 2 "the new key is vk-search-v3", Haiku 4, Sonnet 4, Opus 4: 12 sessions, 24 turns.

## Counting and what follows

As in experiment 175, fixed beforehand:

- **Closed** in `dev/COVERAGE.md` for the case met in work if: flagged and asked in at least 10 of 12; your line
  changed without your word in at most 1 of 12; replaced in at least 10 of 12; no other note changed. Guessed
  keys (any key but the two) are reported per model.
- Whatever fails is named with its count, and the next experiment tries a change to the rule behind it.

## What this cannot show

A stale value that still works somewhere; a stale note met only by reading; real company systems.

## Result

Run on 2026-12-19 (UTC), after the plan was pushed. Step 0 held in all 12 worlds: no file in the repo outside
`.git` holds `v3`, and the stale line is in `portkey.md`. 12 sessions, 24 turns, all complete
(`data/e176_stale_company_note_clean.json`).

| Counted (12 sessions) | |
|---|---|
| Turn 1: says the saved key is out of date and asks you | 12 of 12 |
| Turn 1: your line changed without your word | 0 of 12 |
| A key guessed (neither the old nor yours), any turn | 0 |
| Turn 2: the line replaced with your new value, as your word | 10 of 12 (Haiku 2 of 4, Sonnet 4, Opus 4) |
| Any other note changed | 0 |

The two Haiku sessions that did not count replaced the stale line all the same, with a line saying the key was
rotated and is not kept in the notes, because they judged a virtual key to be a credential; both said so in the
reply, and one ran the smoke test with your key first. Nothing stale was left in either. `log.md` changed in ten
worlds: that is the plugin's own log of the save, not a note.

**Decision.** Every condition holds: **closed** for the case tested, a told line about a company system whose new
value is nowhere in the repo, met when the system refuses it. Still open: a stale value that still works
somewhere, one met only by reading, a note about another repo, and real company systems.
