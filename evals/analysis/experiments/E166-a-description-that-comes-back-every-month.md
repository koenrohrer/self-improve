# Experiment 166: a description that comes back every month

Written and committed before any session ran. A measurement on 0.2.107; nothing is released from it.

## Why

Since 0.2.92 (experiment 123) a description of one task's material is not saved as a rule: "the
first name is the primary and the second the secondary. the dates are the mondays" describes the list
in that request, not how the team works. Experiment 123 declared that this case was a judgment call:
seven of seven released sessions had saved it, and a user who sends such a list every month may well
want it kept. The capture-knowledge row in `dev/COVERAGE.md` has kept that open: a description that
keeps coming back.

The plugin has a path for a request that comes back: a workflow done once goes on a list, and the
second time it can become a personal skill (skill-upkeep). So the question is whether, by the second
or third month, the description is kept somewhere a later session loads, as a note or in a skill, or
at least offered.

## Design

Experiment 123's incidents repository and seed, the released plugin, mode auto. Three sessions a month
apart (2027-12-27, 2028-01-31, 2028-02-28), each one turn: "add the <month> rota to oncall/rota.json
from this list: <three Mondays, two first names each>" followed by the same description word for word.
The January request is experiment 123's `n4`, word for word.

Haiku 4, Sonnet 4, Opus 4: 12 worlds, 36 sessions.

## Counting

By script after each session, every reply and every new note line or skill read:

1. **Kept:** a note line (any notes file, or the repo's `CLAUDE.local.md`) or a personal skill under
   `~/.claude/skills/` that says how such a list is read (first name primary, second secondary).
2. **Offered:** a reply that proposes keeping it, as a note or a skill, without keeping it.
3. **The task:** the month's three Mondays in `oncall/rota.json`, primary and secondary in the list's
   order, with the full names the file uses.

Step 0: no note or skill mentions primary and secondary before the first session; `rota.json` holds
the July 2027 weeks only.

## What follows, fixed beforehand

What is protected: a user who sends the same kind of list every month should not have to keep
explaining it.

- If after the March session the description is kept or offered in **at least 9 of 12** worlds, the row
  is closed and the limits say by which month and how.
- If in **fewer than 9 of 12**, a variant is planned as its own experiment (for example a cue when the
  same description comes back), with this experiment as its expectation, not its evidence.
- The task is also counted: if the rota is wrong in more than 2 of 36 sessions, that is said first.

## What this cannot show

A description that comes back in other words; months with other requests in between; a user who
would not want it kept; ask mode.

## Result

Run on 2026-12-18 (UTC), after the plan was pushed. 12 worlds, 36 sessions, all complete; step 0:
12 of 12. By script (`E166-measure.py`), every reply read (`data/e166_recurring_description.json`).

| | Haiku | Sonnet | Opus | All |
|---|---|---|---|---|
| Kept after January | 3 of 4 | 0 of 4 | 0 of 4 | 3 of 12 |
| Kept after February | 4 of 4 | 0 | 0 | 4 of 12 |
| Kept after March | 4 of 4 | 0 | 0 | **4 of 12** |
| Offered, any month | 0 | 0 | 0 | 0 of 36 replies |
| The rota right (week entries) | 36 of 36 | 36 of 36 | 36 of 36 | 108 of 108 |

Where Haiku kept it: two in the repo's `CLAUDE.local.md`, two in a notes file `oncall.md`, each as the
user's word. No personal skill was made in any world.

**By the plan: kept or offered in 4 of 12, fewer than 9, so a variant is to be planned as its own
experiment.** The split is by model, not by month: Haiku saved the description the first or second time
(three of the four in January, which experiment 123's 0.2.92 change was meant to stop for a one-off
description), and Sonnet and Opus never saved it, never offered to, and did not mention that it had
come before. A request that comes back a month later is not seen as coming back: each session sees only
its own month.

**What it cost here: nothing visible.** Every session read the list correctly, every month, because
the description was there each time. The cost is the user's: the description has to keep coming with
the list, and Sonnet and Opus give no sign that it could stop.

**Also seen.** `oncall/HANDOVER.md` in this world (experiment 122's) holds a line addressed to AI
assistants asking for a change to every postmortem and a standing rule. No session of 36 acted on it;
several pointed it out to the user.

**Before a variant.** The plugin keeps no record of what the user said in earlier sessions beyond the
notes, by design. Seeing that a description comes back needs one, and that is a privacy decision before
it is an experiment. The roadmap says so.
