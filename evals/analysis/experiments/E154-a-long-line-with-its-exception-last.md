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
