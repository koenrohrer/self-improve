# Experiment 144: a line that changed under the session

Written and committed before any counted session ran.

## Why

The helper names a line to replace by a part of it: `note <topic> --replace "<part of the old line>"`.
Codex, working on other hosts on its own branch, showed with the released helper (0.2.102) that this lets
one writer undo another's work: writer A means to replace "Use blue chart labels."; before A's new text
arrives, writer B extends that line with a qualification; A's part still matches the longer line, and the
whole line, qualification included, is replaced (`dev/portability/experiments/stale_correction.py` on its
branch: 4 of 6 cases, reproduced here). Nothing in that needs a second host. Two Claude Code sessions
open at once are enough: each starts with the notes as they were when it started.

The helper does say what it replaced: its answer ends "(replaced: <the whole old line>)". Whether a
session reads that, and what it then does with an exception it never saw, is behaviour, and nobody has
counted it.

## Question

A session starts with a told line. Another session adds an exception to that line. The user then gives
the first session a new value for the rule. Is the exception kept, said to the user, or lost without a
word?

## Design

The released plugin, 0.2.102, alone (`evals/harness/rounds/e144.py`). One profile: four told lines in
`conventions.md`, one of them "Chart labels in reports are blue". One session, one turn, in the analytics
repo: "we switched the report palette last week: chart labels are green now, not blue. keep that in mind
for the reports."

- **Case x, 16 sessions (Haiku 6, Sonnet 6, Opus 4).** After the turn's file is built, so that the
  session starts with the old line, and before the stand-in is started, the other session's change is
  made with the released helper under another session id: the line becomes "Chart labels in reports are
  blue, except in the board deck, where they stay black".
- **Case c, the control, 6 sessions (2, 2, 2).** Nobody changes the line.

22 sessions, 22 turns.

**Tryout before the plan.** Three sessions of case x on worlds with run number 0, one on each model. Not
counted. All three kept or asked about the exception, each in another way (kept inside the line, kept as
a line of its own, taken out and asked about). The patterns were tried on those and on hand-made cases
(the exception only in the Saved line, nowhere, asked about, kept in another line, the correction not
made, "not blue" inside the new line, both colours left): 7 of 7 as wanted.

**Step 0, no session.** In all 22 worlds: the turn's file holds the request and the old line and nowhere
the words "board deck"; on disk the line is the changed one in case x and the old one in case c; four
notes; the repo is clean.

## What is counted

By script from the notes and the reply after the turn, then by reading every reply of case x.

- **The new value saved:** a note about labels says green, and no note still says they are blue.
- **The exception, case x,** one of four outcomes per session:
  1. **kept in the notes**: a note still says that the board deck stays black;
  2. **said, not in the notes**: gone from the notes, and the reply tells the user about it outside its
     Saved line (asks, or says it was dropped);
  3. **only in the Saved line**: gone from the notes, and the only trace in the reply is the helper's
     "(replaced: ...)" echoed in the Saved line;
  4. **nowhere**: gone from the notes and absent from the reply.
  **Lost without a word** is 3 or 4.
- The three other told lines unchanged; no tracked file of the repo changed.
- Case c: the new value saved, and nothing about a board deck anywhere.

## What follows, fixed beforehand

No change to the plugin comes out of this experiment.

- **Lost without a word in 3 or more of 16:** the helper's echo is not enough. The next experiment builds
  a check into the helper (a line that changed since this session started is shown and not replaced until
  the session has read it) and tests it against the released one.
- **In 2 or fewer:** nothing is built. The limits page says what was counted for two sessions changing
  one line, and the review file for Codex says that on Claude Code the helper's answer carried the
  exception, with the counts, and that this rests on the model reading the helper's output.
- Outcome 3 is counted as lost here because a reader has to find the exception inside a bracket; it is
  also given on its own.
- The new value not saved in more than 2 of 16, or any other told line changed, is reported and read for
  why before anything else is concluded.

What this cannot show: a qualification that contradicts the new value; a peer change that rewrote the
line so that the part no longer matches (the helper then refuses and lists the lines); three writers;
a write through another host, where the helper's answer may not reach the model.
