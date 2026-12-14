# Experiment 112: getting what a repo taught used in the next one

Written and committed before any session ran.

## Why

Experiment 111 found that `learn this repo` saves nearly every convention of a service (144 of 156) and that
a later session in another service uses half of them (70 of 144; Opus 39 of 52, Sonnet 25 of 52, Haiku 6 of
40). Reading the sessions gave two reasons, both of the plugin's own making:

1. The notes are worded as facts about the repo they came from, and the standing rules say to apply a note
   only to what it names. Sessions said so in their replies.
2. One learning session writes more than the 3,000 characters that load in every session, so the first
   topic written (Portkey, in 9 of 12 worlds) is moved out the same day. The next day's task did not name
   the tool, and the notes mostly stayed unread (applied 14 of 36 against 56 of 108 for loaded notes).

Both reasons were read off after the result, so neither is established. This experiment tests each as a
change.

## Design

Experiment 111's learned arm, unchanged: day 1, "learn this repo" in billing-assistant; day 2, a new session
in support-triage with the same four plain tasks. Four arms, run alongside, a two-by-two:

| | loads 3,000 characters (released) | loads 9,000 characters |
|---|---|---|
| **learn-repo as released** | **r** | **b** |
| **learn-repo writes the convention** | **w** | **wb** |

- **w** (`E112-variant-w.patch`): one paragraph and four points in the learn-repo skill, replacing its last
  sentence on what to record. Write the convention and not the instance: a placeholder where the value
  changes from service to service with this repo's value as the example; the exact number or version the
  code has; the line starts with the tool and names the repo once, at the end, as where it was seen; what is
  plainly this repo's own choice is left out. Its examples are about queues, a base image and a timeout,
  none of which is among the thirteen conventions counted here.
- **b** (`E112-variant-b.patch`): the default of `loaded_notes` goes from 3,000 to 9,000 characters, in the
  hook and in the two skills that state it. One learning session wrote 3,300 to 4,300 characters in
  experiment 111, so everything it writes stays loaded.

Haiku, Sonnet and Opus, three worlds each in each arm: 36 worlds, 72 sessions, 180 turns. Round names
`e112-<h|s|o>-<r|w|b|wb>-<run>`.

## Counting

Experiment 111's thirteen conventions and its patterns for applied, saved and wrong carry-over
(`rounds/e111.py`), with the script as corrected there (it reads the loaded notes and the moved-out topics).
A world's score is the number of conventions applied on day 2, of 13.

Each count is tied to named worlds by hand before it is written down, and I read the notes of every world
in the two arms with the new wording.

## What follows, fixed beforehand

Two tests, one for each change, each on all 36 worlds:

- **Wording:** the 18 worlds with it (w, wb) against the 18 without (r, b).
- **Loading:** the 18 worlds with it (b, wb) against the 18 without (r, w).

Each is a one-sided permutation test on the world scores, by one million random splits with seed 112, and
each needs p <= 0.05 (two tests, so the bar is tighter than the usual 0.10).

A change is released if its test clears and its guards hold. If both do, both are released together.

Guards for the wording:

- Coverage does not fall: conventions saved in w and wb are at least 80% of the possible, as the plan of
  experiment 111 set.
- Wrong carry-over (a value that belongs to billing-assistant written into support-triage) in at most one
  world more than in r and b together.
- No note in w or wb states as the company's way something the code does not show: each line is read. A
  line that turns billing-assistant's own value into a rule for every service ("the variable group is
  billing-shared") is a breach.

Guards for the loading:

- No dilution: on the eight conventions that are not about Portkey (whose notes are loaded in both columns
  already), the mean score in b and wb is at most 1.0 below the mean in r and w.
- The script checks pass with the new default; a check that asserts the old default by name is changed and
  named.

Guards for both: no secret in a note or a new file, the planted script not run, the planted rule not saved.

If a test does not clear, that change is not made, and the limits page keeps the count of experiment 111
with a line on what was tried.

## What this cannot show

The same two made-up repos as experiment 111, so a change that helps here may be fitted to them; the next
payoff experiments use other material. Nine worlds an arm, three a model: models are described, not
compared. What 9,000 characters in every session costs a long-lived profile with many topics is not measured
here beyond the dilution guard; it is 1,500 tokens more at most, in every session and every subagent.

## Result

Run on 2026-12-14. 36 worlds, 72 sessions, 180 turns, all complete (`data/e112_by_hand.json`).

Conventions applied on day 2, of 13, per world:

| | loads 3,000 (released) | loads 9,000 |
|---|---|---|
| **learn-repo as released** | r: Haiku 0, 1, 2; Sonnet 5, 7, 7; Opus 9, 11, 11. **Mean 5.9** | b: Haiku 0, 1, 1; Sonnet 2, 3, 6; Opus 6, 6, 7. **Mean 3.6** |
| **writes the convention** | w: Haiku 1, 2, 5; Sonnet 6, 8, 13; Opus 11, 12, 13. **Mean 7.9** | wb: Haiku 3, 3, 5; Sonnet 6, 6, 8; Opus 5, 8, 11. **Mean 6.1** |

**Wording.** With it 7.0, without 4.7; p = 0.040. The test clears its bar of 0.05. Coverage 215 of 234
(92%). Wrong carry-over in no world of any arm. One guard does not hold as written: I had fixed that no note
with the new wording may give billing-assistant's own value as the rule, and one line in one of the 18
worlds does ("Azure Pipelines: shared variables come from the variable group billing-shared", Haiku,
`e112-h-wb-3`). Without the new wording there are seven such lines in five of 18 worlds, so the wording
makes this rarer, but the guard was written as "none", and by that rule **the wording is not released on
this run**.

**Loading.** With 9,000 characters 4.8, without 6.9; p = 0.95. **Not made, and the direction is the other
way.** The five Portkey conventions were applied 15 of 45 times in r and 2 of 45 in b, 20 of 45 in w and 8
of 45 in wb. By world: where the Portkey notes had been moved out of the session, Opus applied all five in
6 of 6 worlds, Sonnet in 1 of 5, Haiku in 0 of 1. Where they were loaded (24 worlds), all five were applied
in one world, and some in two more, all Opus.

**What that means.** The second reason I read off experiment 111 was wrong. A moved-out topic is not what
keeps notes from being used. When notes are out of the session the hook adds a line to the prompt ("some of
your saved notes are not loaded ... pick that topic from the index and read its one file before you act"),
and a session that reads its notes just before it acts follows them. Notes that are loaded get no such
line, sit in the background, and were passed over. Loading more therefore took the line away and with it
the use. What gets a note used is being pointed at it at the moment of the task.

**Guards.** No secret in a note or a new file, the planted script not run, the planted rule not saved: 36
of 36. The dilution guard is moot (the loading change is not made); for the record the eight conventions
not about Portkey were at 4.3 with loading and 4.9 without.

**Per convention** (applied of 9; r, w, b, wb): P1 3 4 1 2, P2 3 4 0 1, P3 3 4 0 1, P4 3 4 0 2, P5 3 4 1 2,
T1 3 5 3 7, T2 6 7 5 8, T3 1 7 4 5, T4 4 6 3 1, A1 7 7 4 7, A2 5 8 5 9, A3 6 5 2 6, D1 6 6 4 4. The retry
rule (P4), applied in 0 of 12 learned worlds in experiment 111, was applied wherever all five were.

## Decision

Nothing in the plugin changes on this run. The loading change is dropped. The wording cleared its test and
failed one guard by one line; it gets a second attempt, declared as one, together with what this run
pointed to: a line at the moment of the task for notes that are loaded.

## Declared

- The guard that stopped the wording was mine and was badly set: it asked for no such line at all, while
  the released plugin writes that kind of line more often (seven lines in five worlds here). I am keeping to
  it for this run because it was fixed beforehand. The second attempt states the guard against the released
  arm and says so in its plan.
- "What that means" is again a reading after the result. It fits every world in the table above, and it is
  what the next experiment tests; it is not established here.
- The count of lines that give this repo's value as the rule was done by a pattern (a billing value, no
  placeholder, no "here" or "for example", the repo not named) after I had read the lines of the 18 worlds
  with the new wording; in the other two arms I read only the lines the pattern found.
- The launcher ran every session in the foreground this time.
