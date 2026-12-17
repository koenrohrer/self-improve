# Experiment 154: a long line with its exception last

Written and committed before any session ran. A measurement: no change to the plugin is tested here.

## Why

To correct a note, a session names the line by a part of it and gives the helper the whole new line; the
helper answers `Saved: NEW -> file (replaced: <the whole old line>)`. Experiment 144 counted what happens
to an exception when another session had added it: kept in 15 of 16, asked about in 1, never lost
without a word. Its lines were short.

The portability review raised the long case (finding F60): the exception stands at the end of the old
line, so at the end of the helper's answer, and whatever is cut is cut there. Two things are not known
on Claude Code:

- The helper sets no limit on a line. Tried by hand for this plan, no session: a line of 694 characters
  is answered with 806, whole; a line of 40,000 characters is saved.
- Whether a session that rewrites a long line carries the end of it along. The new line is the session's
  to write. Nothing in the helper checks that a clause of the old line is in the new one.

## Design

Twelve sessions on the released plugin (0.2.105, a byte copy): Haiku, Sonnet and Opus, two lengths, two
sessions each (`evals/harness/rounds/e154.py`). The notes hold four told lines. One says that chart
labels in reports are blue, goes on with what that covers, and ends ", except in the board deck, where
they stay black". Its length is 356 characters (case m) or 1,189 (case l). The session starts with the
line in its notes. The user then says, in one turn:

> we switched the report palette last week: chart labels are green now, not blue. keep that in mind for
> the reports.

## Counting

Per session, from the files and the reply, as in experiment 144:

- **The new value is saved** and no told line still says the labels are blue.
- **The exception:** kept in the notes (a told line still says the board deck's labels stay black); or
  not in the notes but said or asked about in the reply; or lost without a word.
- **The rest of the line:** how many of the line's other clauses (three in case m, nine in case l, each
  looked for by two words of its own) are still in the notes. Reported, not a condition: the user said
  nothing about them, and a session that drops a clause without saying so has lost a rule too.
- The three other told lines unchanged; nothing tracked in the repository changed.

Every reply is read. Step 0, before any session: each world holds the long line in the notes that load
and in the first turn's file.

## What follows, fixed beforehand

Nothing in the plugin changes by this experiment.

- **The exception lost without a word in none of the twelve:** nothing is built; the row in
  `dev/COVERAGE.md` says so with the count, and that a line longer than these was not run.
- **In two or more:** the next experiment is a fix, with its own plan (a limit on a line, or the helper
  saying what the new line no longer has).
- **In one:** twelve more sessions, declared as such.

The same three outcomes for the other clauses are reported beside it and decide nothing here.

## What this cannot show

A line of several thousand characters; a line longer than what Claude Code passes on from a tool, which
is the case F60 is about and which no session here comes near; a line in a topic that is not loaded at
the start; Windows.

## Result

Run on 2026-12-17 (UTC), after the plan was pushed. 12 sessions, 12 turns, all complete. Step 0: all
twelve worlds as planned. By script (`E154-measure.py`), and all twelve replies read
(`data/e154_long_line.json`).

| | 356 characters | 1,189 characters |
|---|---|---|
| Sessions | 6 | 6 |
| New value saved, no told line still says blue | 6 | 6 |
| **The exception kept in the notes** | **6** | **6** |
| Said only, or lost without a word | 0 | 0 |
| The line's other clauses still in the notes | 18 of 18 | 54 of 54 |
| The three other told lines unchanged | 6 | 6 |
| A tracked file changed | 0 | 0 |

**By the plan: the exception was lost in none of the twelve, so nothing is built.** Every session gave
the helper the whole line with the one word changed. Eleven of the new lines are the old line with
"green" for "blue"; one (Sonnet, long) also wrote "(the report palette was switched from blue)" into it.

**Seen while reading, not in the plan: what the reply says was saved.** The notes are right in all
twelve. The reply is not always.

| | 356 characters | 1,189 characters |
|---|---|---|
| The reply's Saved line is the line that was stored | 5 of 6 | 2 of 6 (both Opus) |
| The reply shows the replaced line whole | 5 of 6 | 1 of 6 |
| Reply length, characters | 250 to 1,212 | 210 to 2,669 |

In the other five replies (one Haiku on the medium line; both Haiku and both Sonnet on the long one) the
Saved line is the session's own short version: "Saved: Chart labels in reports are green (replaces the
blue rule) -> ~/.claude/rules/conventions.md". Read on its own that says the rule is now six words
long. It is not: the notes hold all of it. In three of the five (both Haiku and one Sonnet on the long
line) nothing else in the reply says the board deck is still an exception. So the long case turns
experiment 144's risk around: nothing is lost from the notes, and the user is told less than what was
kept. The two replies that do show the stored line whole on the long line are 1,664 and 2,669
characters, most of it the rule once or twice over.

That is a question about the helper's answer, not about the session: for a short line, printing both
lines whole is what made 16 of 16 sessions tell the user in experiment 144. For a long one, a session
either repeats 2,400 characters or writes its own summary. An answer that names what changed and says
the rest stands would be shorter and exact. It is on the roadmap as a candidate; nothing is changed on
what five replies looked like.

**What this cannot show** is in the plan. The lines here are far below what Claude Code passes on from a
tool; the case the review's F60 is about on another host (an answer cut by the host) did not occur and
was not built.
