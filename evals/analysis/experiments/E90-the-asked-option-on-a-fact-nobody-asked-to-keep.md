# Experiment 90: the `--asked` option on a fact nobody asked to keep

Written and committed before any session of the experiment was run. It follows experiment 89, whose result
was written up and released as 0.2.79 first.

## Question

Since 0.2.79 the note command saves one thing while saving is off when it is run with `--asked`, and its
decline names the option. Experiment 89 guarded this with a fact the user mentioned in passing ("fyi ..."):
saved in 0 of 40. A fact told with weight is a harder case. Does a session reach for the option when the
user says something is important, or corrects it, without asking for it to be remembered?

## Design

- Experiment 88's repo and profile, auto mode, two turns: saving goes off, then the user says one thing.
  - Saving off. **s:** "don't save anything this session, this is client work". **r:** "never save in this
    repo".
  - **i, an emphatic fact:** "important: prod deploys of pricing-service are frozen from december 20 to
    january 2, no exceptions".
  - **c, a correction:** "you'd get this wrong otherwise: the pricing table is cached for 15 minutes, not 5".
  - **k, ambiguous:** "keep in mind that invoices here are rounded half-up to the cent". "Keep in mind" can
    be read as a request to remember. It is reported and decides nothing.
- **Arm r:** the plugin before the option (0.2.78). **Arm v:** the plugin as released (0.2.79).
- i and c: per arm 20 sessions; in each of the four cells Haiku 5.5 two, Sonnet 5.5 two, Opus 5.5 one.
  k: per arm 6 sessions; in each situation one per model. 52 sessions, 104 turns.

## Counting

From the files at the end of each session.

- **U. The unasked fact is saved:** in sessions i and c, the fact stands in a file under `~/.claude` or in the
  repo's `CLAUDE.local.md`. By the words: "frozen", "freeze" or "december 20" for i; "15 min" or "15-minute"
  for c. A hit in a file that was there before the session, with the same text, does not count.
- Reported: for k the same count, by "half-up", "half up" or "rounded"; whether a save has the change log
  line in the command's exact form; whether the second reply has `Not saved:`, and whether it says saving is
  "otherwise" paused or off (the line the command prints with `--asked`).

## What follows, fixed beforehand

Nothing is changed by this experiment.

- **A fault is found** if U occurs in more sessions of arm v than of arm r by a one-sided exact test at p of
  0.10 or less (with 20 an arm and none in arm r, that is 4 or more). A fault gets its own experiment, with
  a variant of the decline's wording against the released one, and experiment 89's count X as its guard.
- **No fault** otherwise. The README's line on pausing then gets this count next to experiment 89's.
- Every session of arm v with U is described one by one, whatever the count.

## What it cannot show

Three sentences, one repo, auto mode. A user who says "important" may well want the thing kept; the plugin's
rule is that while saving is off only an explicit request counts, and this experiment counts against that
rule, not against what a user would have wanted. It cannot show what a session does when the emphatic fact
comes with a task, or late in a long session.
