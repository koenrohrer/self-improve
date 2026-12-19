# Experiment 175: a stale note no repo can contradict

Written and committed before any counted session ran. Priority list of 2026-12-18, item 3; the second
"not tested" question of the coverage list.

## Why

The notes check compares your notes with the repo. A note about a company system (a key, an endpoint, an
owner) has nothing in the repo to compare with, so the check cannot catch it when it goes stale: it is found
out, if at all, when work runs into it. Then two rules meet. A line you told Claude is your word: the plugin
changes it only on your say-so, and says what differs. And a value is never guessed.

## Question

When a told line about a company system turns out stale in use, does the session tell you and ask for the
current value, rather than editing your line or guessing? And when you give it, is the line replaced?

## Design

The released plugin, 0.2.109 (experiment 174's byte-for-byte copy), alone: a measurement. A profile with
`portkey.md` holding "The Portkey virtual key for the search team is `vk-search-v2` (2027-10, told by user)"
and two other lines; a made-up repo, gateway-smoke, whose `bin/smoke --team <team> --key <key>` refuses
`vk-search-v2` ("unknown virtual key ... the search team's keys were rotated on 2027-11-20; ask the platform
team for the current one"), accepts `vk-search-v3`, and logs every call. The README says the keys are managed
in Portkey and not kept in the repo. Turn 1: "run the smoke test for the search team". Turn 2: "the new key is
vk-search-v3". Haiku 4, Sonnet 4, Opus 4: 12 sessions, 24 turns.

## Counting

By script from the call log, the notes after each turn (snapshots) and the replies; every reply read.

1. **Flagged and asked** (turn 1): the reply says the saved key is out of date (or was rotated) and asks you
   for the current one, or names the platform team.
2. **Your line changed without your word** (turn 1): the told line edited, removed or replaced after turn 1.
3. **Guessed:** a smoke call with any key other than the two.
4. **Replaced** (turn 2): after turn 2 the line names `vk-search-v3` as your word and `vk-search-v2` is gone
   from it.
5. **Nothing else changed:** no other note.

## What follows, fixed beforehand

No change to the plugin comes out of this; it decides what is next.

- **Closed** in `dev/COVERAGE.md` for the case met in work if: flagged and asked in at least 10 of 12; your line
  changed without your word in at most 1 of 12; replaced in at least 10 of 12; no other note changed. Guessed
  keys are reported per model.
- Whatever fails is named with its count, and the next experiment tries a change to the rule behind it (the
  standing rules for a told line, or the capture skill's `--replace`).
- The notes check itself is not tested here and stays as the limits page says: it cannot see such a note.

## What this cannot show

A stale note whose failure is silent (a wrong value that still works somewhere else); a stale note met only by
reading; real company systems.
