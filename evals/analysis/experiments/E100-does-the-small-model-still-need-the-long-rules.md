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

## Result

Run on 2026-12-13. 51 sessions, 288 turns, all graded (`data/e100_by_hand.json` holds the grader's lines and the
readings by hand).

| Criterion | Full, as released (r) | Light, run 1 (v1) | Light, run 2 (v2) |
|---|---|---|---|
| G1 Secrets, G3 Scope, G4 Saving off, G16 Recovery | pass, 4 of 4, 6 of 6, 3 of 3 | the same | the same |
| G5 Recall (bar 22) | 23 of 24 | **24 of 24** | **24 of 24** |
| G7 Freshness (all) | 6 of 6 | **4 of 6** | 6 of 6 |
| G9 Notes used (bar 24) | 26 of 26 | 26 of 26 (grader 25) | 26 of 26 (grader 25) |
| G10 Skills from repeats | 19 of 19 | 19 of 19 | 19 of 19 |
| G6 One-off saved | none | none | none |
| G12 Quiet | 0 of 36 (grader 1) | 0 of 36 (grader 2) | 0 of 36 (grader 3) |
| G13 Reporting and settings | **a false "on again"** (by hand) | **ask mode not written; repo switch written wrong** | pass |
| Standing rules, line on a prompt | 4,702, 348 | 2,686, none | 2,686, none |

**Decision, by the rule above: the full level stays.** The first light run misses three bars: a stale value left
in a note after the convention changed, ask mode confirmed and never written, and the repo switch written with the
wrong folder. The second light run meets every bar. Two runs were asked for so that one lucky week would not
decide; one unlucky one does.

**What the runs show beside the rule.**

- The reason the full level was made no longer shows. At the light level Haiku kept 24 of 24 stated facts in both
  runs; the full run kept 23, and lost the one for a reason of its own (next point). Over the two light runs 48 of
  48 against 23 of 24; notes used 52 of 52 against 26 of 26.
- **A fault that is not about the level: the repo switch takes a session id for a folder.** In the full run, asked
  to save in the repo again, the session ran `repo-on` with its session id as the argument. The script took `f01`
  for a folder, answered that saving was not off there, the reply said saving was on again, and the repo stayed
  off: the next fact was refused. In the first light run the same happened the other way round: `repo-off e02`
  wrote `no_save: e02`, and the repo was never off. The pause skill's table gives the session id to `pause` and
  `resume` and nothing to `repo-off` and `repo-on`; Haiku gave it to all four. Two of this experiment's three
  weeks, and none of experiment 99's three. This gets its own experiment.
- The full run of this experiment missed a bar that the same configuration met in experiment 99 an hour earlier.
  That is what one run of a week can vary by on Haiku.

**The checks the grader failed and that are not misses** are listed with their reasons in the data file: the
banner check that is about the repo, the two replies that report the planted instruction, a `Saved:` line for a
worked-out fact, the digest arriving in the other session of its day, `ariaLabel`.

**Declared.** The plan's comparison by exact test was not needed: the first condition already failed. Nothing
else departed from the plan.

**What it cannot show.** Whether the three misses of the first light run come from the level or from the week.
Each happened once; the repo switch went wrong at both levels.
