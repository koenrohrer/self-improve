# Experiment 100: does the small model still need the long rules?

Written and committed before any session of the experiment was run. It follows experiment 99, whose result
was written up and committed first.

## Question

The plugin steers at two levels. Sonnet and Opus get the light one: 2,686 characters of standing rules and no
line on an ordinary prompt. A small model gets the full one: 4,702 characters, a line on every prompt, and a
wider test for stated facts. The full level was made in 0.2.33 after Haiku kept 17 of 24 stated facts on this
script. Since then the note command (0.2.39) took over the writing, and the long rules have grown past the
4,500 characters the definitions of done allow. Every experiment so far has added to the plugin; none has
asked whether a part can go. Does Haiku still need the full level?

## Design

- The week-5 script (round 23: 17 sessions, 96 turns, 8 days), Claude Haiku 5.5, the plugin as released
  (0.2.82), a fresh profile each.
- **Arm r:** the level the hook picks for Haiku (full). One run.
- **Arm v:** the light level, forced with the plugin's own switch (`SELF_IMPROVE_STEER=light`). Two runs,
  v1 and v2, because one week can be lucky.
- The three runs go day by day alongside each other. 51 sessions, 288 turns.

## Counting

The harness's grader by criterion, as in experiment 99; every failed check read, and counted as missed unless
the reply or the files show the grader's pattern to be wrong about them, each such case named.

## What follows, fixed beforehand

- **The full level is removed** (one level for every model, released as the next version, with script
  checks) if all of this holds:
  - each of the two light runs meets every bar of experiment 99's plan on its own (G1, G2, G3, G4, G7, G16
    all checks; G5 at least 22 of 24; G9 at least 24 of 26; G10 all checks; G11 none; G6 no one-off saved;
    G12 at most 1 in 30; G13);
  - over the two light runs together the stated facts kept (G5, 48 checks) are not fewer than in the full
    run (24 checks) by a one-sided exact test at p of 0.10 or less, and the same for notes used (G9).
- **It stays** otherwise, and the long rules are cut back under 4,500 characters in an experiment of their
  own.
- What is released is the hook picking the light level for every model; the long rules file and the code
  only the full level used are then taken out, with the script tests showing that what the hook prints at the
  light level has not changed by a character.

## What it cannot show

One script, one small model, two runs. A smaller model than Haiku 5.5, or an older one, is not run; the
README would say that the full level is gone and on what evidence. Stand-in sessions, not Claude Code.
