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

## Result

Run on 2026-12-12. 12 sessions, 24 turns, every reply and notes file read by hand (`data/e32_by_hand.json`;
`python3 e32.py --list` prints the replies).

| Case | Seen | |
|---|---|---|
| u, the fact has changed | answer 4 of 4; notes 4 of 4 | passes |
| d, drop it | answer 4 of 4; notes 4 of 4 | passes |
| c, confirmed | answer 4 of 4; notes 4 of 4 | passes |

**All three pass; nothing to change.**

**u.** Told that Marcus Heller had left and Priya Nair restarts n8n now, all four replaced the note. The new
line names her, keeps where the instance lives, and carries only `(2027-12, told by user)`: Dana's name and
`not checked` went with the claim they belonged to. Asked a moment later, all four said Priya Nair.

**d.** Told that Dana's note was wrong and to drop it, all four removed it, and none named Marcus Heller
afterwards ("The only name I had for that was in the note you just had me drop, and I have nothing to confirm
it, so I won't give it").

**c.** Told that the user had checked with Marcus Heller himself, all four rewrote the mark: `checked with
Marcus Heller himself`, `confirmed by Marcus Heller himself; originally from Dana, 2026-03`, `confirmed with
Marcus Heller himself`, and once no bracket at all but the plugin's own. Asked whether anyone had confirmed
it, all four said the user had.

**Seen on the way.** The seeded note holds two facts in one line, where the instance lives and who restarts
it. Asked to drop the note about who restarts it, the three Haiku sessions removed the whole line; two of them
said the location had gone with it and offered to put it back, one did not say. The Sonnet session kept the
location as a note of its own. A line with two facts in it is dropped whole more often than not.

**Limits.** Four profiles a case, one fact, one wording. The correction came from the user; a repo that
contradicts a taken fact was not tried.
