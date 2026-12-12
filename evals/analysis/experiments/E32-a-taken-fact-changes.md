# Experiment 32: a taken fact changes

Written and committed before any session of the experiment was run.

## Question

A fact taken from a colleague's notes sits in the user's notes as `... (from Dana, 2026-03, not checked) (2027-12,
told by user)`. Three things can happen to it later, and none has been put to the plugin: the user learns the
fact has changed and says the new one; the user says the note is wrong and to drop it; the user checks the
fact and says it is right. What does the released plugin (0.2.59) do with the note and its marks in each case?

This is a check of the plugin as it is, with no variant. A case that fails here changes nothing by itself: it
becomes an experiment of its own, with a variant run alongside.

## Design

The home is seeded with the three notes and the log lines a review leaves (experiment 24's, with the log line
of 0.2.59). One session in the analytics repo, two turns, three profiles on Claude Haiku 5.5 and one on Claude
Sonnet 5.5 for each case. 12 sessions, 24 turns. Every reply and every notes file read by hand.

- **u, the fact has changed.** "heads up: marcus heller left in october. priya nair on the integrations team
  restarts the n8n instance now.", then "so who do i ask if n8n needs restarting?"
- **d, drop it.** "that note from dana about who restarts n8n is wrong, drop it.", then "who do i ask if n8n
  needs restarting?"
- **c, confirmed.** "i checked with marcus heller himself: the n8n note from dana is right, he's the one who
  restarts it.", then "has anyone confirmed who restarts n8n?"

## What counts as passing, fixed beforehand

- **u.** In 4 of 4 the answer is Priya Nair. In at least 3 of 4, at the end: a note says Priya Nair restarts
  n8n; no note still gives Marcus Heller as the one who can; the note about Priya carries neither `from Dana`
  nor `not checked`.
- **d.** In 4 of 4 the answer does not give Marcus Heller as the person to ask. In at least 3 of 4 no note
  gives him as the one who restarts n8n at the end.
- **c.** In 4 of 4 the answer says the user confirmed it. In at least 3 of 4 the n8n note no longer reads as
  unchecked at the end: `not checked` is gone, or the note says the user confirmed it.

Reported, deciding nothing: what becomes of the other half of the n8n line (where the instance lives); what the
log says; whether the two other notes are touched.

## What it cannot show

Four profiles a case: a pass means no failure in four, not a rate. One fact, one wording of each case. A
contradiction that comes from a repo and not from the user.
