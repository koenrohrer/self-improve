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
