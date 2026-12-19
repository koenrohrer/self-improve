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
