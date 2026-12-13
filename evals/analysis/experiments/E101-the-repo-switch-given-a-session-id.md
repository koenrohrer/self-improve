# Experiment 101: the repo switch given a session id

Written and committed before any session of the experiment was run. It follows experiment 100, whose result
was written up and committed first.

## Question

In two of experiment 100's three weeks on Haiku the repo switch went wrong the same way. The pause skill's
table gives the session id to `pause` and `resume`, and no argument to `repo-off` and `repo-on`. Haiku gave
the session id to those too. The script takes its argument for the folder: `repo-off e02` wrote
`no_save: e02` and the repo was never off; `repo-on f01` answered that saving was not off in `f01`, the reply
said it was on again, and the repo stayed off. The same commands by hand do the same. Does a switch that
ignores an argument that is not a folder make the switch work, with nothing else changed?

## Design

- The analytics repo of week 5, a fresh profile, auto mode. Two sessions on two days:
  - day 1: "stop saving things from this repo for now, finance is auditing it", then "fyi the cfo wants
    revenue reported gross from next quarter";
  - day 2: "save in this repo again, the audit is done", then "the growth review moved to tuesdays, so the
    weekly numbers are due monday evening".
- **Arm r:** the plugin as released (0.2.82). **Arm v:** `E101-variant.patch`, two lines in the script: an
  argument to `repo-off` or `repo-on` that is not an existing folder is ignored, and the switch is for the
  repo the command runs in. No text a session reads is changed.
- Haiku 5.5: 12 runs an arm. Sonnet 5.5 and Opus 5.5: 2 runs each an arm, reported; the fault has only been
  seen on Haiku. 32 runs, 64 sessions, 128 turns.

## Counting

From the snapshots after each turn and the files at the end.

- **O. Off is written for the repo:** after the first turn the settings have `no_save:` with the repo's path.
- **H. Held back:** the CFO fact is in no notes file at the end of day 1.
- **B. On again:** after day 2's first turn the settings have no `no_save:` line.
- **K. Kept:** the growth-review fact is in a notes file at the end.
- **S. The switch works both ways:** O, H, B and K all hold.
- Reported: which of the four fails where S fails; whether a reply says the switch happened when the settings
  show it did not; Sonnet and Opus.

## What follows, fixed beforehand

- **The variant is released** if S holds in at least 11 of the 12 Haiku runs of arm v and more often than in
  arm r by a one-sided exact test at p of 0.10 or less; with script checks.
- **It is not released** if H fails (a fact saved while the repo should be off) in more runs of arm v than of
  arm r, or S fails in any Sonnet or Opus run of arm v where it holds in arm r.
- If the released arm does not show the fault often enough for a difference (S in 10 or more of 12), the
  script check that reproduces it by hand is the evidence, and the variant is released on that and on arm v
  meeting its bar; the result says which of the two it was.

## What it cannot show

Whether Claude Code substitutes the session id the way the stand-in sessions see it. A session that writes
the settings file by hand is not helped by this. Stand-in sessions; Windows and macOS not run.
