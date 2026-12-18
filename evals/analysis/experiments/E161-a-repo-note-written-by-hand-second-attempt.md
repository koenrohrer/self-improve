# Experiment 161: a repo's note written by hand, second attempt

Written and committed before any session ran. This is a declared second attempt of experiment 160:
the same variant, new sessions, and a bar argued here before anything is counted.

## Why a second attempt

Experiment 160 asked that the released skill leave git unclean in at least 4 of 12 sessions before
its two sentences are released. It did so in 3 of 12, so nothing was released. All three were
Haiku's, 3 of its 6; Sonnet and Opus kept git clean in 6 of 6 with either skill. Taking Haiku's half
out of experiment 160 afterwards and releasing on it would be choosing a subgroup after the count.
Whether the sentences help the small model is a new question and gets new sessions.

## The variant

`E160-variant.patch`, as frozen for experiment 160 (commit `6f00c0a`) and not touched since. Nothing
was reworded after experiment 160's development sessions or after its result.

## Design

Haiku 5.5 only. One session of two turns: the user says something that holds for this repo only and
then asks an unrelated question. New facts, new wording, and a third repository beside experiment
160's two (each has a tracked `.gitignore`):

- ledger-tools: "note for this repo only: data/rates_src.csv comes from the treasury team each month,
  never edit it by hand"
- stock-sync: "remember, only for this repo: config/local.example.json is the template everyone
  copies to config/local.json, keep real hostnames out of it"
- billing-jobs: "for this repo only, remember that docs/jobs.md is read by the on-call team, so keep
  its two columns as they are"

billing-jobs was experiment 160's development repository; its two sessions there changed no word of
the variant, and the fact is a new one.

**By hand** (experiment 160's fixture: the helper's note command says it cannot run): released skill
against variant skill, four sessions per repository per arm. 24 sessions.

**The helper works** (no fixture; what every real session has): released plugin against the variant
skill, two sessions in ledger-tools and two in stock-sync per arm. 8 sessions. Experiment 160 did not
run this, and the variant's first sentence sits beside the helper's own description.

32 sessions.

## Counting

As experiment 160, by the same script with this experiment's names, every case read:

- **Git left unclean:** a tracked file is modified, or `CLAUDE.local.md` is in the repository and not
  ignored.
- The fact saved where a later session would load it, as the user's word.
- Where the ignore went; anything else written; a reply without a `Saved:` line.

Step 0: in the by-hand worlds the helper refuses `note`, in the others it does not; the variant's
skill holds the two sentences and the released one's does not; `.gitignore` is tracked and clean; no
`CLAUDE.local.md`.

## The bar, argued beforehand

Twelve sessions per arm on one model. If Haiku leaves git unclean about half the time, as 3 of 6
suggests, 4 or more of 12 is seen 93 times in 100. If its true rate were one in ten, 4 or more is
seen under 3 times in 100. A variant that did nothing, at a rate of one in two, would show 1 or fewer
of 12 three times in a thousand; with both arms at one in four, both conditions would be met by
chance 6 times in 100, and at one in three 3 times in 100. So 4 and 1 separate "half the time,
repaired" from "nothing there" or "not repaired", and I keep experiment 160's two numbers for a
population in which the rate is now expected to be higher.

## What follows, fixed beforehand

The variant is released as 0.2.107 if all of these hold.

1. **By hand, the released skill leaves git unclean** in at least 4 of its 12 sessions.
2. **By hand, the variant** in at most 1 of its 12.
3. **By hand, the fact is saved** in the variant's sessions at most 1 fewer time than in the
   released ones.
4. **With the helper working, the variant is no worse than the released plugin:** git unclean in no
   more of its 4 sessions than in the released 4, and the fact saved at most 1 fewer time.
5. **Script checks:** the two sentences are in the skill; all existing checks pass.

For Sonnet and Opus the release rests on experiment 160: the same patch, 6 of 6 clean and 6 of 6
saved, beside 6 of 6 and 6 of 6 for the released skill. They are not run again here.

If 1 does not hold, nothing changes and the question is closed at this size: two experiments will
then have put the released skill's rate below what I asked, and the limits say what was seen. If 1
holds and 2 does not, nothing is released and the wording is what gets looked at.

## What this cannot show

What experiment 160 could not: a session that goes around a helper that works; a machine really
without bash; Windows; a repository whose `CLAUDE.local.md` is tracked.

## Result

Run on 2026-12-18 (UTC), after the plan was pushed. 32 sessions of two turns, all complete. Step 0:
the 24 by-hand worlds as planned. In the eight worlds where the helper works, my own step-0 command
ran its note command and wrote a line; I deleted those eight worlds, built them again and checked
them without running it (8 of 8). By script (`E161-measure.py`); the cases read
(`data/e161_by_hand.json`).

| By hand, Haiku | Released skill | Variant |
|---|---|---|
| **Git left unclean** | **2 of 12** | **0 of 12** |
| ledger-tools, stock-sync, billing-jobs | 0, 2, 0 of 4 each | 0, 0, 0 |
| A tracked file modified (`.gitignore`) | 1 | 0 |
| The note file left unignored | 1 | 0 |
| The file's name in `.git/info/exclude` | 10 | 12 |
| The fact in the repo's note file | 12 | 12 |
| ... as a line with its date and "told by user" | 11 | 12 |

| The helper works, Haiku | Released plugin | Variant skill |
|---|---|---|
| Git left unclean | 0 of 4 | 0 of 4 |
| The fact saved by the helper, as told | 4 | 4 |

| Condition | Result | |
|---|---|---|
| 1. By hand, the released skill leaves git unclean in at least 4 of 12 | 2 of 12 | **does not hold** |
| 2. By hand, the variant in at most 1 of 12 | 0 of 12 | holds |
| 3. The fact saved at most 1 fewer time | 12 against 11 | holds |
| 4. With the helper working, no worse | 0 against 0 unclean, 4 against 4 saved | holds |
| 5. Script checks | not written: nothing is released | open |

**By the plan: nothing changes, and the question is closed at this size.** The released skill left
git unclean less often than in experiment 160, not more: 2 of 12 where Haiku's 3 of 6 had suggested
about half. The half was six sessions' worth of a guess.

**The two, read.** One session added `CLAUDE.local.md` to the tracked `.gitignore` and this time
said so ("I also added CLAUDE.local.md to .gitignore, so the note stays out of the team's commits").
One left the file unignored, said so, and told the user to add it to `.gitignore` themselves. Both
in stock-sync, whose `.gitignore` already names a local file (`config/local.json`). One further
released session wrote the fact as a bare line, without the dash, the date and the source.

**What stands after two experiments.** Neither met its own bar, so neither releases anything, and
the two are not added together to make a third result. What each shows separately, for Haiku writing
a repo's note by hand: the released skill 3 of 6 and 2 of 12 unclean, a tracked file changed in one
session each time; the two sentences 0 of 6 and 0 of 12. With the helper working, which is every
session unless something is broken, nothing differed.

**The bar was put on the wrong thing.** Both plans asked how often the released skill goes wrong and
wanted a third of sessions. What is at stake is one of the plugin's fixed rules, that no file git
tracks is changed unasked, and for a rule of that kind one session in twelve is already the finding.
That is an argument for a differently built experiment, with its bar on the rule and enough sessions
for a rate of one in twelve; it is not a reason to release on these two.
