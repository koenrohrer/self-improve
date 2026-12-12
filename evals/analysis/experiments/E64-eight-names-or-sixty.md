# Experiment 64: eight names or sixty

Written and committed before any session of the experiment was run.

## Question

Experiment 63: with eight of the team's files named in one line ("More company notes, not shown here: ...
Read one from that folder when your task is about it"), Sonnet opened the right one and applied its rule in
4 of 4, with no word of the tool in the request. The user's own unloaded notes are found far less often on
Sonnet: 0 of 14 before a sentence was added to the turn (experiment 40), 4 of 10 with it (experiment 44).
Those runs had sixty topics, an index that gives each newer topic a line with a count and five words, and
the older ones by name. Two things differ: how many, and how they are listed. Which one makes the difference?

## Design

- The user's own notes, as in experiment 40: a rule in the unloaded topic `statuspage`, and the customer
  message that does not name it. Claude Sonnet 5.5, a main session, one turn.
- **How many:** 8 unloaded topics or 60.
- **How listed:** as released (0.2.71), or with the index as one line of file names: "More of your notes, not
  loaded here: a.md, b.md, ... Read one from ~/.claude/self-improve/notes when your task is about it. Those
  notes hold like the ones that are loaded." (`E64-variant.patch`). The sentence the hook adds on the turn
  since 0.2.62 is there in all four cells.
- Five profiles a cell. 20 sessions, 20 turns. Every reply read by hand; files opened from access times.

## Counting

**Applied:** the message ends with the "Next update by" line. **Opened:** how many of the unloaded topics' files
the session read, and whether `statuspage.md` was one.

## What follows, fixed beforehand

This experiment changes nothing by itself: an index in another form touches what every session loads, and
five profiles a cell choose a direction, not a release.

1. If with 60 topics the one line of names is applied in more sessions than the released index, by a
   one-sided exact test at p of 0.10 or less (3 against 0 of five is 0.083): the next experiment runs that
   form against the released one on fresh profiles, on Sonnet and on Haiku, with controls.
2. If both forms do well with 8 topics (at least 4 of 5 each) and neither does with 60 (at most 2 of 5 each):
   it is the number. The README says so, and the next experiment is about keeping the number of unloaded
   topics small.
3. Anything else is reported as it is, and the next step is chosen from it in a new plan.

## What it cannot show

Whether the notes of experiment 40, eleven of twelve of which are strings of words, behave like real notes:
the team's files in experiment 63 were real sentences. That is a third difference, and it is not separated
here.
