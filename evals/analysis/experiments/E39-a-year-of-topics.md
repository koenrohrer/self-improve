# Experiment 39: a year of topics against the size budget

Written and committed before the measurement was run. No sessions: this one measures the helper script.

## Question

Since 0.2.40 the notes that load in every session have a budget (`loaded_notes`, 3,000 characters). When
the notes outgrow it, whole topic files move out of the loaded folder, and an index line for each stays
behind. Round 36 passed with eleven topics, "two test weeks put together, not a real year". The index has one
line a topic and nothing bounds it. After a year, with many more topics, does what loads in every session
still fit the budget?

## Design

- A fresh home folder for each size. Three files that always stay loaded: working style (8 notes), conventions
  (10), about me (5). Then T topics of 12 notes each, added one topic after another through the plugin's own
  note command, the way a session saves them. T is 10, 20, 30, 40, 60, 80 and 120.
- Topic names are tool and system names of the kind a platform engineer meets, 6 to 22 characters. Notes are
  built from a fixed word list to the lengths of the notes that stand-in sessions wrote in experiments 30 to
  38 (measured before this plan was committed; the deciles are in `e39.py`).
- Measured after the last save: the characters in the loaded folder without the state file, as the script
  tests count them; how many of them are the index; how many topics are still loaded.

## Decision, fixed beforehand

- Loaded size over 3,000 characters at any T up to 40: the index needs a bound. A bound is designed, covered by
  script tests, and then checked with sessions (are notes of a topic the index no longer spells out still
  found?) before it is released.
- Over 3,000 only above 40 topics: stated as a limit, with the number of topics at which it happens.
- Never over: nothing to do.

Forty is a judgment of what a year holds for one engineer: round 36's two test weeks gave eleven topics, and
topics level off as the tools repeat.

## What it cannot show

Whether a longer index hurts a session. Real notes, whose words decide what an index line says.
