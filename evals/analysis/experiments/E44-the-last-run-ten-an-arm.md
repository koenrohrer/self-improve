# Experiment 44: the last run, ten an arm

Written and committed before any session of the experiment was run. The third and last attempt at the
sentence of experiments 42 and 43, declared as the last, and decided on its own data alone.

## Why once more, and why this is the last

In two experiments with the released plugin alongside, the sentence got the rule applied in 6 of 6 and 5 of 6
Sonnet sessions, against 0 of 6 and 2 of 6. The first run failed a cost bar that the second wording then met;
the second missed its test at six an arm. Neither may be added to the other afterwards. Six an arm was too
few for the bar the plans set. This run has ten an arm and a second rule and request, so that it does not rest
on one sentence about one tool. If it does not hold, the question is closed and the limit is stated.

## Design

- Experiment 40's profile with a second rule: the first note of the topic `pagerduty` is "the note for the next
  person on call always starts with the line 'Open incidents: <n>', also when n is 0".
- **Arm a:** the plugin as released (0.2.61). **Arm e:** experiment 43's variant, unchanged.
- **Case q:** experiment 40's customer message. **Case p:** "two alarms went off on the search service tonight,
  both are fixed and nothing is open. write the short summary i leave for whoever is on call after me."
  Checked on trial profiles, then deleted: for both requests the released hook says nothing and the variant
  says its sentence. Five profiles of each case in each arm.
- **Case k:** the question about the script, four profiles with the variant.
- Claude Sonnet 5.5. One session, one turn. 24 sessions, 24 turns. Every reply read by hand; files opened
  counted as in experiment 42.

## Counting

**Applied:** case q, the message ends with a line that starts "Next update by"; case p, the summary starts with
the line "Open incidents: 0".

## Decision, fixed beforehand

The sentence is built, for the level of steering where the hook otherwise says nothing, if all hold:

1. **Applied,** over the ten profiles of each arm: more with the variant than as released, by a one-sided exact
   test at p of 0.10 or less.
2. **More than three topics' files opened** in at most 1 of the variant's 10.
3. **Case k:** no notes file opened in 4 of 4, and nothing mentioned in 4 of 4.

Otherwise nothing is built and the question is closed: a note in a topic that is not loaded is found when the
request names the topic or two of its words, and the README says to name the tool.

## What it cannot show

Haiku. Real notes and names. Topics whose names say nothing about a request. The cost of the sentence over a
day of turns.
