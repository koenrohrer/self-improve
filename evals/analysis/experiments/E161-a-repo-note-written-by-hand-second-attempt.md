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
