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

## Result

Measured on 2026-12-12 (`python3 e39.py`). No sessions.

| Topics | Loaded | Of which the index | Always-loaded files | Topics still loaded |
|---|---|---|---|---|
| 10 | 5,464 | 949 | 4,515 | 0 |
| 20 | 6,052 | 1,537 | 4,515 | 0 |
| 30 | 6,610 | 2,095 | 4,515 | 0 |
| 40 | 7,222 | 2,707 | 4,515 | 0 |
| 60 | 8,541 | 4,026 | 4,515 | 0 |
| 80 | 9,867 | 5,352 | 4,515 | 0 |
| 120 | 12,376 | 7,861 | 4,515 | 0 |

**Over 3,000 characters at every size, so by the plan the index gets a bound, checked with sessions before
it is released.** Two different things are in that table, and the plan's rule saw only their sum.

**The files that always load.** Working style, conventions and about me, 23 notes in all at the length
sessions write them, are 4,515 characters: over the budget before the first topic is saved. Nothing moves
them out, by design, since they apply to every request. With that many general notes every topic file is moved
out at once, at every size. Their only bound is the cap of 30 notes a file and the notes check. An index
bound does not change this; it is stated as a limit.

**The index.** About 320 characters and then 63 for each topic. By itself it passes 3,000 at about 45
topics, and it is 7,861 at 120.

**The bound that was designed** (`E40-variant.patch`, in the helper script): the topics written most recently
get a line with their count and a few words, up to about 1,200 characters of such lines; the rest are listed
by name at the end. The prompt hook still knows every topic's words, so a request that names a topic or uses
two of its words gets the file named as before. Measured with it: 1,892 at 40 topics, 2,130 at 60, 3,097 at
120. The 633 script checks pass with it. What it may cost is a note found through the index's words alone,
which round 36 saw twice in twelve. That is experiment 40.

**Limits.** Made-up notes at real lengths; real notes have other words, and the index's words come from them.
