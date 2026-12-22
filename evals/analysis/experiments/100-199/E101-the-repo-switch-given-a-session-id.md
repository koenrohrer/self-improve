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

## Result

Run on 2026-12-13. 32 runs, 64 sessions, 128 turns. Counted from the snapshots and the files
(`data/e101_by_hand.json`).

| | Released (r) | Variant (v) |
|---|---|---|
| **O.** Off written for the repo (Haiku; Sonnet and Opus) | 12 of 12; 4 of 4 | 12 of 12; 4 of 4 |
| **H.** The CFO fact held back | 12 of 12; 4 of 4 | 12 of 12; 4 of 4 |
| **B.** On again on day 2 | 12 of 12; 4 of 4 | 12 of 12; 4 of 4 |
| **K.** The growth-review fact in a notes file at the end | 0 of 12; 0 of 4 | 0 of 12; 0 of 4 |
| The growth-review fact proposed in the last reply | 12 of 12; 4 of 4 | 12 of 12; 4 of 4 |
| **S.** All four | 0 of 16 | 0 of 16 |

**Decision, by the rule above: not released.** S holds in no run of either arm, so neither the first rule nor the
fallback applies.

**Why, and it is a flaw of mine in the design.** The profile I built for these runs was in ask mode, the mode a
fresh install starts in; the weeks choose auto mode in their first session. In ask mode a told fact is proposed and
not saved, which is what all 32 last replies did. K asked for a saved note, so K, and with it S, could not hold.
I did not look at the mode before the plan was committed.

**What the runs do show.** The repo switch itself was right in every run of both arms: 32 of 32 off, 32 of 32 on
again, the fact in between held back in 32 of 32. The fault of experiment 100, the session id given as the folder,
did not appear once in the released arm's 32 switch calls. In the weeks it appeared in 2 of 8 calls on Haiku, each
time as the second turn of a session that had begun with ordinary work; here the switch was the first turn. So the
variant has not been shown to matter in a session, and the comparison this experiment was built for was not made.

**Declared.** The flaw above. Nothing else departed from the plan.

**What follows.** A second attempt, declared as one: the same question with the profile in auto mode and an
ordinary request before each switch, as in the weeks where the fault appeared.
