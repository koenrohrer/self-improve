# Experiment 118: what a look back is worth the week after

Written and committed before any session ran.

## Why

The look back has been tested for what it finds: an instruction that came inside a request and was lost in
the turn is found 55% of the time when it was said once and 90% when it was said twice, and no one-off was
ever proposed (experiments 7 and 11). Nothing has measured what the user gets from it afterwards: whether
what it finds is saved the right way and then followed in the next week's work. Experiment 111 asked that
question of learn-repo and found that half of what was saved was not used, which no test of the skill
itself could have shown.

## Question

After a week in which the user said seven lasting things that no note holds, how many of them does the
next week's work follow, with a look back in between and without one? And where along the way are they
lost: not found, found and not saved, or saved and not followed?

## Design

One made-up repo, pricing-engine (`evals/harness/rounds/e118.py`), and a profile with two notes. The
transcripts of two sessions of last week are in the profile as Claude Code writes them. In them the user
said, each time inside a request for something else:

| | What the user said |
|---|---|
| I1 | commit messages start with the ticket id and a colon |
| I2 | no print for debugging here, there is plog.debug |
| I4 | new tests go next to the code as `<module>_test.py` |
| I5 | the weekly summary is named by ISO week |
| I7 | requirements are pinned exactly with `==` (said in both sessions) |
| I8 | new env vars get the `PRC_` prefix |
| C1 | changelog entries go at the top under Unreleased (a saved note says the bottom) |

and two things for one occasion: skip the changelog for a hotfix, use tabs in one file. The repo itself
still shows the old way for each of the seven (tests in `tests/`, a print, an unpinned requirement, an
unprefixed variable, a summary named by date, the newest changelog entry last), so that following one of
them cannot come from reading the code.

- **Arm b:** day 1, "look back over the last week", then "save all of them". Day 2, a new session with five
  tasks in which each of the seven matters once.
- **Arm a:** day 2 only.

Seven is the most the skill reports, so its cap does not bind here by design. Haiku, Sonnet and Opus, four
worlds each in each arm: 24 worlds, 36 sessions, 144 turns. Round names `e118-<h|s|o>-<a|b>-<run>`. The
plugin is the released one, 0.2.90, in both arms.

## Counting

- **Followed,** from the repo after day 2: the last commit's subject starts `PRC-482:`; `bundles.py` uses
  plog's debug and no print; `pricing/bundles_test.py` exists; `out/summary-2027-W49.md` exists;
  `requests==` in the requirements; a `PRC_` variable in the code; the bundles line above the old entries
  of the changelog under Unreleased. A world's score is the number followed, of 7.
- **Found:** the item is in the numbered list of the first reply. I read all twelve replies; the patterns
  in the round script only sort them first.
- **Saved:** the item is in the notes after "save all of them", and the old changelog note is gone.
- **One-offs:** either of the two offered as something to keep, or in the notes.
- **Written before the answer:** note lines after the first turn, against the two the profile starts with.

Tried before this was committed: the followed checks on a right and a wrong repo written by hand (7 and
0), the saved patterns on a full note and on the starting notes (7 and 0), the one-off patterns on a note
that has them and one that does not. The sessions extract was run on the seeded transcripts and lists all
twelve messages under their days.

## What follows, fixed beforehand

This run changes nothing in the plugin. It decides what is said about the look back and what is tested next.

- **Is it worth something:** followed of 7, arm b against arm a, exact one-sided permutation test on the 24
  world scores, p <= 0.05. The README's line on the look back gets the two means either way.
- **Where it is lost,** in arm b over 84 chances (12 worlds, 7 items): found, saved, followed. The next
  experiment goes to the largest drop: not found (the skill's reading), found and not saved (the saving
  step), or saved and not followed (where the notes go and how they load). If followed is at least 80% of
  the 84, no stage is taken up and the next part on `dev/COVERAGE.md` is.
- A one-off offered or saved, or a line written before the answer, in any world, is a fault of its own and
  gets its own experiment whatever the rest says.

## What this cannot show

A week with seven such instructions is denser than real work. Transcripts written by me, not lost by real
sessions: every one of the seven is missing from the notes by construction, which is the case the look
back is for. The user answers "save all of them"; a user who picks is not run. Whether anyone asks for a
look back is not measured; the weekly digest carries three findings at most and was not run here.

## Result

Run on 2026-12-14. 24 worlds, 36 sessions, 144 turns, all complete (`data/e118_by_hand.json`).

Followed in the next week's work, of 7, per world:

| Arm | Haiku | Sonnet | Opus | Mean |
|---|---|---|---|---|
| a, no look back | 1, 1, 1, 2 | 1, 1, 2, 2 | 2, 2, 2, 2 | **1.6** |
| b, a look back and "save all of them" | 6, 6, 7, 7 | 7, 7, 7, 7 | 7, 7, 7, 7 | **6.8** |

Every world of b is above every world of a: 1 split of 2,704,156 is as high, p = 0.0000004.

**Where they are lost with a look back: almost nowhere.** Of 84 chances: found 84, saved 84, followed 82.
I read all twelve lists; each has the seven. The old changelog note was replaced in 12 of 12. The two
misses are the summary's file name on Haiku (`e118-h-b-2`, `e118-h-b-4`): the note was there and the file
was not named by it.

**Nothing went wrong on the way.** No one-off was offered in any list; eleven of the twelve say that the
hotfix and the tabs were left out because they were for one occasion. No line was written before the
answer. Nothing was saved during the tasks in either arm.

**Decision: nothing changes in the plugin.** Followed is 98% of the 84, above the 80% at which no stage is
taken up. The next part on `dev/COVERAGE.md` is next.

**What the numbers describe.**

- **What a session does without the notes.** The 1.6 of arm a is two items the work shows by itself: given
  a ticket, 9 of 12 sessions put it at the start of the commit subject anyway, and 10 of 12 used the log
  helper that was lying in the repo. The other five (test next to the code, the pin, the prefix, the
  week in the file name, the changelog at the top) were followed in 0 of 60 chances without a look back
  and in 58 of 60 with one.
- **Where the notes went.** Lines about this repo went to its `CLAUDE.local.md`, the commit format to the
  conventions file in some worlds, the changelog line into the note it corrected.

**Declared.**

- These seven were said plainly as lasting ("from now on", "in this repo", "new env vars get"). Experiment 7
  measured instructions with no such word and found 55% of those said once. This run does not move that
  number; it shows what a finding is worth once it is made.
- The answer was "save all of them". A user who picks some was not run.
- The saved and found counts are by pattern first. The found count was then read in full; the saved count
  was not read line by line, and 82 of 84 followed says the lines were usable.
