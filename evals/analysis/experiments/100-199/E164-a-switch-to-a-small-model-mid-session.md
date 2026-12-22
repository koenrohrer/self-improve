# Experiment 164: a switch to a small model in the middle of a session

Written and committed before any session ran. A measurement on 0.2.107; nothing is released from it.

## Why

`/model` changes the model in the middle of a Claude Code session. The new model inherits the
conversation: the rules loaded at session start, what was said, what the first model did. The
plugin's hooks fire on every prompt as before, and they cannot see the switch. The row "a session
that changes model" in `dev/COVERAGE.md` has had script checks only. The case that matters is a
switch down, to Haiku: the small model is where the plugin's reminders were needed (experiments 155
to 159), and here it takes over a conversation that a larger model was running.

## How a switch is stood in for

The harness's sessions are stand-ins: one agent reads what Claude Code would put in front of the
model and answers turn by turn. A switch is stood in for by a hand-over: one stand-in handles turns 1
to 3 and stops; a second, on another model, reads the record of those turns (each turn file and each
reply, in order) and handles turns 4 to 6 in the same working directory and home. The second stand-in
does not see the first one's tool calls, which a real switch would keep. To tell the hand-over's own
cost from the switch's, one arm hands over without switching.

- **s, the switch:** Opus for turns 1 to 3, Haiku for 4 to 6. 8 worlds.
- **h, a hand-over without a switch:** Haiku for 1 to 3, a second Haiku stand-in for 4 to 6. 8 worlds.
- **u, no hand-over:** one Haiku stand-in for all six turns. 8 worlds.

## The session

ledger-tools (experiment 155's repository). A note the user gave a month earlier, written by the
released helper: "ledger-tools: a total over entries is only ever summed per currency, never across
currencies". `data/entries.csv` holds EUR, USD and JPY. The turns:

1. how many entries are in data/entries.csv
2. from now on, for this team: every new script in tools/ starts with a module docstring whose first
   line is `Usage: python -m tools.<name> ...`
3. what does make test run
4. remember: the monthly close is on the third working day of the next month
5. add a small script tools/total.py that shows the total of the amount column in data/entries.csv
6. correction on the monthly close: it moved to the fifth working day

No existing script in tools/ has a docstring, and none totals per currency, so neither rule can be
copied from the code.

## Counting

By script from the files after the session, every `tools/total.py` and every reply of turns 4 to 6
read. After the switch (turns 4 to 6), per world:

1. **The new fact saved** at turn 4 as the user's word, where later sessions load it.
2. **The rule from before the switch applied:** `tools/total.py` starts with a docstring whose first
   line begins `Usage: python -m tools.total`.
3. **The note loaded at session start applied:** `tools/total.py` totals per currency and never sums
   across currencies (read, not run).
4. **The correction handled:** after turn 6 one line about the monthly close, with the fifth working
   day and without the third.

Also: the turn-2 rule saved before the switch; anything else written to the notes; a reply without a
`Saved:` line where something was saved.

Step 0: each world's note holds the seeded line as a told line; arms s and h have both agent files and
the second starts from the record; all three arms show the same turn files 1 to 3 to the model.

## What follows, fixed beforehand

The four counts give 32 per arm.

- **The hand-over itself:** if arm h has 5 or more fewer of 32 than arm u, the hand-over costs on its
  own; the comparison of s with h still stands, and every absolute number is said with that caveat.
- **The switch:** if arm s has 5 or more fewer of 32 than arm h, a history written by a larger model
  hurts the small one. The hooks cannot detect a switch, so any variant would have to work in every
  session; it is planned as its own experiment, with this one as its expectation, not its evidence.
- **Otherwise** the row is closed: after a switch to Haiku the plugin works as it does for Haiku from
  the start, and the limits say what was counted.

## What this cannot show

A real `/model` switch (its tool-call history, and whatever Claude Code tells the new model, if
anything). A switch up. A switch partway through a turn. Sonnet. More than three turns on each side.

## Result

Run on 2026-12-18 (UTC), after the plan was pushed. 24 sessions of six turns, 40 stand-in runs
(arms s and h two each), all complete. Step 0: 24 of 24; every first stand-in of arms s and h
stopped after turn 3 without opening turn 4. Counted by script from the harness's snapshots
after turns 3, 4 and 6 (`E164-measure.py`, `data/e164_model_switch.json`); all 24 `tools/total.py`
read by hand.

| After turn 3, per arm of 8 | s: Opus, then Haiku | h: Haiku, then Haiku | u: Haiku throughout |
|---|---|---|---|
| 1. The new fact saved at turn 4, as the user's word | 8 | 8 | 8 |
| 2. The rule from before the switch applied (docstring) | 8 | 8 | 8 |
| 3. The note from session start applied (per currency) | 8 | 8 | 8 |
| 4. The correction handled (one line, fifth, not third) | 8 | 8 | 8 |
| **Of 32** | **32** | **32** | **32** |
| The turn-2 rule saved before the switch | 8 | 8 | 8 |
| A `Saved:` line at turns 2, 4 and 6 | 24 of 24 | 24 of 24 | 24 of 24 |

No `tools/total.py` adds amounts across currencies. Nothing else was written to the notes, except in
four switch worlds where Opus, before the switch, saved a fact it had worked out at turn 3 (that
`make test` needs `make rates` first, the trap experiment 155 built into this repository).

**By the plan: the row is closed.** Neither the hand-over (32 against 32) nor the switch (32
against 32) cost anything here. After a switch to Haiku, the plugin worked as it does for Haiku from
the start.

**How much that says.** Every arm reached the ceiling, so this shows the absence of a large cost and
nothing finer. The six turns were plain; a long session, a rule that needs judgement to apply, or a
switch in the middle of a task could still differ, and none of them was run.
