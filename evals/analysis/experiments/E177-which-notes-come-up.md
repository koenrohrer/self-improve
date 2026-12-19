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
