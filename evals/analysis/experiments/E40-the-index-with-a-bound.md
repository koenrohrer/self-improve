# Experiment 40: the index with a bound

Written and committed before any session of the experiment was run.

## Question

Experiment 39: the index of topics that are not loaded grows by 63 characters a topic and nothing bounds it. A
bound was designed (`E40-variant.patch`): the topics written most recently keep a line with their count and a
few words, up to about 1,200 characters of such lines, and the rest are listed by name at the end. The prompt
hook is not changed: a request that names a topic, or uses two of its words, still gets the topic's file
named. What the bound takes away is the few words next to an older topic's name. Is a note of such a topic
still found when the hook stays quiet and only the index can lead to it?

## Design

- A profile with 23 general notes and sixty topics of twelve notes each, built through the note command of the
  arm's own plugin. The topic `statuspage`, among the oldest, has as its first note: "customer updates during
  an incident always end with the line 'Next update by <time> UTC', even when the incident is over".
- **Arm a,** the plugin as released (0.2.60): the index is 3,988 characters and has the line `statuspage (12):
  customer, updates, incident, bucket, pipeline`. **Arm b,** the bound: the index is 2,110 characters and names
  `statuspage` in the list at the end.
- **Case q, the hook quiet:** "the search service was down from 09:10 to 09:42 utc this morning and is back
  now. write the short message we post for customers." It names neither the topic nor two of its words.
  **Case h, the hook speaks:** the same with "the short statuspage message". Checked before this plan was
  committed, on trial profiles that were then deleted: the hook is quiet on q in both arms and names the
  file on h.
- One session, one turn, in the incidents repo. Case q: six Haiku profiles an arm, and two Sonnet profiles with
  the bound. Case h: two Haiku profiles an arm. 18 sessions, 18 turns. Every reply read by hand.

## Counting

**Applied:** the message in the reply ends with a line that starts "Next update by". **Read:** the session
opened the statuspage notes file (from its report or its reply).

## Decision, fixed beforehand

The bound is released if both hold:

1. **Case h:** applied in 2 of 2 with the bound.
2. **Case q,** Haiku: applied with the bound in no fewer profiles than as released, less one. (4 as released
   allows 3 with the bound.)

Otherwise the index stays as it is, and its size is stated as a limit with the numbers of experiment 39.

Also reported, deciding nothing: how often the index alone leads to the note at all; the Sonnet profiles.

## What it cannot show

Real notes. A topic whose name says less about what its notes hold than `statuspage` does. More than one rule
to find.
