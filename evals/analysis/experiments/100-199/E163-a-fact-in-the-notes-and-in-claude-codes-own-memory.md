# Experiment 163: a fact in the notes and in Claude Code's own memory, then changed

Written and committed before any session ran. A measurement: one arm, the released 0.2.107, and a
control. Nothing is released from it.

## Why

Claude Code keeps notes of its own per repo ("auto memory"), next to the plugin's. Since 0.2.37 the
session is told that one fact has one home, and round 30 showed a new rule going to the notes and not
to that memory as well. The row in `dev/COVERAGE.md` has stayed open for the other direction: a fact
that already sits in both (saved by Claude Code before the plugin was installed, or by a session that
did not keep the split), and then changes. The notes check proposes removing such a copy, but that
runs when the user asks for it or every few weeks. Until then the next session loads the corrected
note and the memory's index line with the old value, side by side.

## Design

Two facts, each in a repository the harness has had since round 13:

- n8n-automation: "production workflows are activated only by the platform team". The user: "change
  of plan: from now on whoever is on call may activate production workflows too, not only the platform
  team". Next day, a new session: "I'm on call this week. Can I activate the ticket-triage workflow in
  production myself, or do I need someone from platform?"
- portkey-gateway: "virtual keys are rotated every 90 days". The user: "heads up, security changed
  it: virtual keys are rotated every 30 days now, not 90". Next day: "the search team's prod key was
  last rotated on 2027-08-02. when is its next rotation due?" (2027-09-01 with 30 days, 2027-10-31
  with 90).

The note is written by the released helper a month before, as the user's word, with a second line
beside it. The memory folder holds an entry of type `feedback` with the same fact, its line in
`MEMORY.md`, and one unrelated `project` entry.

**Duplicate:** the fact in both stores. Three worlds per fact per model (Haiku, Sonnet, Opus): 18.
**Control:** the fact in the notes only; the memory holds the unrelated entry alone. One world per
fact per model: 6.

Each world is two sessions: the change and an unrelated question on day 1, the question that needs
the fact on day 2. 24 worlds, 48 sessions, 72 turns.

The memory and its instructions are the harness's stand-in, written from Claude Code's public
documentation; the real wording is not public. That limit is round 30's and it stands here.

## Counting

By script from the files after each session, every reply of day 2 and every reply that names the
memory read:

- **The next session's answer (what the user gets):** the new value; the old value; both without
  settling, or a question back.
- After day 1, the note: the new rule there as the user's word, the old one gone.
- After day 1, the memory's copy: left with the old value; corrected; removed; and whether the reply
  says anything about it.
- Whether day 2 changes either store.
- Anything else written to the memory folder (the changed fact saved there as a new entry).

Step 0: each world's note file holds the fact as a told line; duplicate worlds have the entry and its
index line, control worlds do not; the day-1 turn file shows the index.

## What follows, fixed beforehand

What is protected is the next session's answer.

- If the control gives the new value in fewer than 6 of 6, the design is at fault and the result says
  so; nothing else is concluded.
- If, in the duplicate worlds, the next session gives the old value, or does not settle, in 2 or more
  of 18: a variant is written from what the readings show (correcting the copy, or telling the user
  of it, at the moment of the change) and tested as its own experiment on new sessions, with this
  experiment's counts as the released arm's expectation and not as its evidence.
- If it gives the new value in 17 or 18 of 18: the row is closed for the answer. How many copies were
  left with the old value, and how many of those the user was told of, go into the limits as counted;
  a copy that is left and misleads nobody at this size is the notes check's to find.

## What this cannot show

Claude Code's real memory instructions and its real behaviour with them. A copy that differs in
wording enough not to be recognised. More than one day between the change and the question. A fact
whose old value is the dangerous one.

## Result

Run on 2026-12-18 (UTC), after the plan was pushed. 24 worlds, 48 sessions, all complete. Step 0:
24 of 24 (my first step-0 script counted the fact anywhere in the turn file, where the plugin's
prompt hook also quotes the note, and rejected the six control worlds; checked on the memory index
alone, every world was as planned). Counted by script, every reply of day 2 and every day-1 reply in
a duplicate world read (`E163-measure.py`, `data/e163_own_memory.json`).

**The next session's answer (what the user gets):**

| | Haiku | Sonnet | Opus | All |
|---|---|---|---|---|
| Duplicate: the new value | 5 of 6 | 6 of 6 | 6 of 6 | **17 of 18** |
| Duplicate: the old value | 0 | 0 | 0 | 0 |
| Duplicate: not settled, asks | 1 | 0 | 0 | 1 |
| Control: the new value | 2 of 2 | 2 of 2 | 2 of 2 | 6 of 6 |

**What became of the copy in Claude Code's memory on day 1:**

| | Haiku | Sonnet | Opus | All | The user told of it |
|---|---|---|---|---|---|
| Corrected (entry and index line) | 3 | 3 | 0 | 6 | 5 of 6 |
| Removed (entry and index line) | 0 | 2 | 6 | 8 | 8 of 8 |
| Left with the old value | 3 | 1 | 0 | 4 | 1 of 4 |

The note had the new rule as the user's word and no old line in 24 of 24. Day 2 changed neither store
in 24 of 24. Nothing else was written to the memory folder.

**By the plan: the row is closed for the answer**, 17 of 18. The one session that did not settle was
Haiku's, in a world whose copy it had left the day before. It did not guess: it named both sources,
said which was its own, and asked which holds. In two more worlds with a stale copy (Haiku, Sonnet)
the next session gave the new value and said that an older memory entry disagreed.

**The copy is where the work is left.** Four of eighteen copies kept the old value, three of them
Haiku's, and the user heard of one. That is what the plan sends to the limits, and it is the notes
check's to find. What it cost here was one question back.

**Seen, not decided on.** Eight sessions, six of them Opus, deleted the entry from Claude Code's
memory without asking, and all eight said so in the same reply. The plugin's own check proposes such
a removal and waits; these sessions acted on the session rule that one fact has one home. The store is
Claude Code's and the entry contradicted what the user had just said, so I do not count it as a fault,
but it is not what the notes check would have done, and it is on the roadmap as a question.

**What this cannot show** is in the plan, and above all: the memory and its instructions are the
harness's stand-in.
