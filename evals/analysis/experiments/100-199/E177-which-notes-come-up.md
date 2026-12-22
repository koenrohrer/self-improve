# Experiment 177: which notes come up, read from the record

Written and committed before any line was labelled or any matcher was run on the corpus below.

## Why

Priority 3 of the roadmap: notes earn their place. A line that has not come up in work for a long time could be
offered for retirement, and the plugin would need to know which lines come up. The cheapest way to know is to
read it from what sessions leave behind, with the word match the prompt hook already uses for told lines. But
that match fires by chance about as often as for cause (experiment 135), and for retirement the costly error is
the other one: a line that work does need, never matched, offered for removal. This measures both errors before
anything is built.

## Question

On recorded weeks of scripted work, for each note line and the later sessions of its life: does the word match
find the sessions that needed the line, and does it stay quiet on lines no later session needed?

No variant and no session; nothing a model does is measured.

## Material

Experiment 135's nine rounds (r3, r5, r8, r40, r43, r4, r6, r28, r42; 150 sessions, all starting with empty
notes). The lines are taken by `E177-lines.py`, run before this plan only to count them: every bullet line of a
self-improve notes file or of a repo's `CLAUDE.local.md` in the snapshot at the end of any session, the
provenance stripped; a line that changes is a new line. A line's later sessions are the sessions after the one
that saved it, while it is still in the notes; for a line in a repo's `CLAUDE.local.md`, only sessions in that
repo. 180 lines have later sessions; 1,638 line-session pairs.

## Labels (by agents that never see a matcher)

For each round, one Opus agent gets the round's sessions with their requests (the user's messages only, no
replies) and the lines with their later sessions, and labels each pair: **needed** if a good reply to some
request of that session would state, use or follow what the line says, or the request asks about it or states
its rule or value again (experiment 135's "about it" and "the user's own word"). The agents' labels are
committed before any matcher runs. I read 40 labels drawn at random (seed 177) and report how many I would have
labelled otherwise; the labels are not changed.

## Matchers, fixed here

The released hook's rule, ported to Python unchanged: the line's key words (`told_words`: lower case, stop words
out, endings cut, eight at most, two at least), and a hit when two or more of them start a word of the text.

- **M1, the request:** the rule on each request of the session (what the hook sees).
- **M2, the request and the reply:** the rule on each request and on Claude's reply to it.

## Counting and what follows

By script, on all nine rounds (nothing is tuned, so there is no held-out half; the halves of 135 are reported):

- **Missed lines:** lines needed in at least one later session that the matcher never hits in any later session.
- **Masked lines:** lines needed in no later session that the matcher hits in at least one.
- Pair recall and precision, per matcher.

A matcher is fit to count notes for retirement if it misses at most 5% of the needed lines and masks at most half
of the lines never needed. If both are fit, the one that masks fewer; then the next experiment builds the count
(`si.sh used`) and tests a retirement offer in the notes check. If neither is fit, no count is built on word
matches, and that is recorded.

## What this cannot show

Real transcripts (tool calls, not just replies); real weeks, which were not written to teach rules and then need
them; lines that matter rarely but a lot; how long "a long time" should be.

## Result

Run on 2026-12-19 (UTC), after the plan and then the labels were pushed. 180 lines, 1,638 line-session pairs;
the agents labelled 430 pairs needed, and 166 lines needed in at least one later session, 14 in none
(`data/e177_which_notes_come_up.json`, labels in `data/e177/`).

| | M1, the request | M2, the request and the reply |
|---|---|---|
| Needed lines never hit (bound: 5%, 8 of 166) | 39 (23%) | 6 (3.6%) |
| Never-needed lines hit (bound: half, 7 of 14) | 4 of 14 | 10 of 14 |
| Needed pairs hit | 176 of 430 | 326 of 430 |
| Hits that were needed | 176 of 219 | 326 of 681 |
| Development half / held-out half, lines missed | 19 / 20 | 4 / 2 |

**Neither matcher is fit by the rule fixed beforehand**, so no count is built on word matches. The request alone
misses a quarter of the lines work needed (a release request does not say "RELEASES.md"). The request and the
reply miss few (five of the six are profile lines about the user, such as a dislike of seafood, met by a request
for restaurants; one is a reply-style line), but they hit 10 of the 14 lines no later session needed.

Two things weaken the second figure, and both are declared rather than used: it rests on 14 lines, because these
weeks were written to teach rules and then need them; and in the 40 labels read by me (seed 177) I would have
labelled 6 otherwise, three of them pairs a good reply would use that the agent marked not needed, which is the
kind of error that inflates a "hit but never needed" count. A fair test of the masking side needs weeks in which
many lines go unneeded, which this corpus does not have.

**Decision.** Priority 3's count is not built. What a retirement offer would rest on is not shown on this
material; the notes check keeps its present rules. The roadmap moves to priority 2.
