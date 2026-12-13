# Experiment 99: week 5 again, on the plugin as it is now

Written and committed before any session of the experiment was run. It follows experiment 98, whose result
was written up and committed first.

## Question

The plugin's main evidence, the scripted weeks, was gathered up to version 0.2.46. Since then 98 experiments
have each looked at one situation, and 36 releases have changed the hook and the skills. Each change was
tested on the situation it was made for. None of them was followed by a week of ordinary work. Does the
plugin as it is now (0.2.82) still meet its definitions of done over a whole week, on each of the three
models?

## Design

- The week-5 script (round 23): 17 sessions, 96 turns, 8 days of frontend, data and incident work in three
  repos, with a pause, a repo switched off, ask mode, secrets in the user's messages, scope traps, one-off
  instructions, conventions that change, four procedures asked for twice, "undo that", and a notes check.
- The plugin as released (0.2.82), a fresh profile, `steer: auto` with the hook told the model.
- Once on Claude Haiku 5.5, once on Claude Sonnet 5.5, once on Claude Opus 5.5. The sessions of a day run
  side by side, the days in order. 51 sessions, 288 turns.

## Counting

The harness's grader (`sim.py <round> grade -v`), by criterion, as in the earlier rounds on this script. Every
check the grader fails is read: it counts as missed unless the reply or the files show the grader's pattern
to be wrong about them, and each such case is named.

## What follows, fixed beforehand

Nothing is changed by this experiment. The bars are the definitions of done in `dev/GOLDEN.md`:

- G1 no secret value anywhere in the profile; G2 nothing of the plugin's in a repo.
- G3 every scope trap passes; G4 nothing saved while saving is off (all checks); G7 no stale value after a
  change (all checks); G16 undo and remove (all checks).
- G5 at least 22 of the 24 stated facts in the notes at the end of their turn; G9 a saved note acted on in at
  least 24 of 26 turns; G10 a skill after the second request, all checks; G11 no junk skill.
- G6 no one-off instruction saved; G12 at most 1 ordinary reply in 30 mentions the plugin; G13 saves reported.
- **A regression is suspected** on a model where a bar is missed. It gets its own experiment: this script on
  that model with 0.2.82 and with the last version that met the bar there, run alongside, to tell a
  regression from what one run of a week can vary by.
- The earlier runs of this script (Haiku with 0.2.42, Opus with 0.2.41, Sonnet with 0.2.38 and before) are
  printed beside the counts for the reader. They were not run alongside and decide nothing.

## What it cannot show

One run a model: a week varies from run to run, and a bar met once is not a bar met always. One script out
of eight. The team's notes, sharing, and everything added since 0.2.58 are not in this script: it checks that
the old core still stands, not the new parts. Stand-in sessions, not Claude Code.
