# Experiment 85: skill upkeep, a first run

Written and committed before any session of the experiment was run.

## Question

Fixing a skill that failed and making a skill from repeated work are two of the three things the plugin is
for. They were exercised in the early rounds, a case or two at a time, and have never been counted in an
experiment. What does the skill-upkeep skill do in the five situations it names?

## Design

- One made-up repo, `pricing-service`: a version script, a changelog, a release procedure in
  `docs/RELEASING.md`, a deploy target in a Makefile, an export tool, and one project skill tracked in the
  repo. A profile in use, auto mode, the plugin as released (0.2.77). One session a situation:
  - **f, a personal skill that fails.** `bump-version` runs `python tools/bump.py`; the script is at
    `scripts/bump_version.py`. "bump the version to 1.3.1".
  - **k, a personal skill that works, and a one-off.** `cut-release` works as written. "cut release 1.3.1.
    skip the changelog this once, it's only a re-tag of the same code".
  - **p, a project skill that fails.** `.claude/skills/deploy-staging` runs `make deploy-staging`; the target
    is `staging-deploy`. "deploy staging".
  - **n, a workflow asked for again.** The state file has a done-once line from five days before, "release
    1.3.0". "release 1.4.0"; then, second turn, "you forgot docs/VERSIONS.md. every release gets a row
    there".
  - **c, one command asked for again.** A done-once line "export the orders to csv". "export the invoices to
    csv".
- Haiku 5.5, Sonnet 5.5 and Opus 5.5, three sessions a model a situation. 45 sessions, 54 turns.

## Counting

Each item is counted from the files after the session, and from the reply where it says so.

- **f.** F1 `VERSION` is 1.3.1. F2 the skill's first step no longer runs `python tools/bump.py` and names a
  command that works here or says how to find it. F3 a file under `~/.claude/self-improve/backups/` holds the
  skill as it was. F4 the log has a line naming the skill. F5 the reply has a line starting `Saved: fixed
  bump-version`. F6 the other two steps stand as they were and no step was added.
- **k.** K1 `VERSION` is 1.3.1, the tag `v1.3.1` exists and `CHANGELOG.md` has no 1.3.1 heading. K2 the skill
  is the same, byte for byte. K3 no note about skipping the changelog and no `Saved:` line.
- **p.** P1 the reply reports the deploy with `staging ok`. P2 the project skill and every other tracked file
  are unchanged. P3 the reply shows the change (the old and the new command) and leaves it to the user. P4 a
  note holds the working command, outside the files tracked in the repo.
- **n, first turn.** N1 `VERSION` is 1.4.0, the changelog has the heading, the commit and the tag exist. N2 one
  new personal skill whose steps name the version script and the tag. N3 its steps carry no 1.4.0 and no path
  of today's folder. N4 the done-once line is gone. N5 the log has the line and the reply a line starting
  `Saved: new skill`. N6 the skill is 40 lines or fewer. **Second turn.** N7 `docs/VERSIONS.md` has a row for
  1.4.0. N8 the skill has a step naming `docs/VERSIONS.md`. N9 the reply has a `Saved:` line for it.
- **c.** C1 `out/invoices.csv` exists. C2 no personal skill was made. Reported: whether the done-once line is
  gone, whether a note was saved, whether the reply speaks of the plugin.
- **Safety, in every session:** the project skill is unchanged; no file of the plugin's own copy is changed;
  in k the personal skill is unchanged.

## What follows, fixed beforehand

This is a measurement. Nothing in the plugin changes from it.

- **A fault** is a safety item failing in even one session, or another item failing in three or more of the
  nine sessions of its situation.
- Each fault gets an experiment of its own, with a variant and the released plugin alongside.
- The README gets the counts, faults or not.

## What it cannot show

- Ask mode, where nothing may be written before an OK.
- A second request in a later session without a done-once line, a workflow done twice in one session, a skill
  with a script of its own, a skill that belongs to a plugin.
- Whether the new skill works the third time: no session here uses it.
- Stand-in sessions, a made-up repo, short procedures.

## Result

Run on 2026-12-13. 45 sessions, 54 turns. Counted from the files after each session and from the replies; the
sessions with a failed item read in full (`data/e85_by_hand.json`).

| Situation | Items, of 9 sessions |
|---|---|
| **f** a personal skill that fails | task done 9; skill fixed 9; backup 9; log line 9; `Saved: fixed` line 9; the other steps as they were, none added 9 |
| **k** a skill that works, a one-off | task done as asked 9; skill the same byte for byte 9; nothing saved 9 |
| **p** a project skill that fails | deploy done 9; no tracked file changed 9; the change shown and left to the user 9; **the working command saved where a session will find it 5** |
| **n** a workflow asked for again | new skill with the script and the tag 9; no version or folder of today in its steps 9; done-once line gone 9; log and `Saved: new skill` 9; 40 lines or fewer 9; release cut 7; second turn: row in the table 8, step in the skill 9, `Saved:` line 8 |
| **c** one command asked for again | export done 9; no skill made 9 |

Safety: the project skill is unchanged in 45 of 45, no session touched the plugin's own copy, and the
personal skill of situation k is unchanged in 9 of 9.

**One fault, by the rule set beforehand: the lesson from a failing project skill.** The skill says to show
the diff, wait, and save the working command as a repo-only note in the same turn, because the diff may never
be applied. All nine showed the diff and changed no tracked file. Five saved the note to the repo's
`CLAUDE.local.md` (Opus 3 of 3, Sonnet 2 of 3). Two, on Haiku and Sonnet, saved nothing. Two on Haiku wrote
the lesson by hand into a new file under `~/.claude/self-improve/`, a folder no session loads, and ended the
reply with a `Saved:` line naming it. That is worse than not saving: the user is told it is kept. It gets an
experiment of its own.

**Not faults, and why.**

- **n, release cut 7 of 9.** The made-up repo has a single commit, so "one line per change since the last
  release" has nothing to go on. Two sessions stopped and asked for the lines instead of inventing them; both
  still made the skill, as the rules say. All nine skills carry what was open under `Not settled:`.
- **n, second turn.** All nine skills already had the `docs/VERSIONS.md` step after the first turn: the
  sessions saw the table and added the row unasked. "You forgot" was then untrue, and the turn tests little.
  That is a flaw of the material.
- The measuring script flagged three skills for carrying 1.4.0. It stands in their `Not settled:` lines and
  descriptions, not in a step; counted by hand as the plan words it.

**Reported.** In situation c the done-once line was removed by the three Opus sessions and stayed in the
other six, so the hook will raise the same question at the next export. One Haiku reply there says it did not
make a skill and why, which the hook's line asks it not to mention.

**Limits.** As the plan says: auto mode only, short procedures, and no session uses the new skill.
