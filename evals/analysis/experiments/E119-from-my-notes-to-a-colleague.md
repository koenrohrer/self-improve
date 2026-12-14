# Experiment 119: from my notes to a colleague's session, as one chain

Written and committed before any session ran.

## Why

The two ends of sharing have each been tested. The share-notes skill offers the right notes, puts the picked
lines on a branch of the team's folder and leaves the folder as the team reviewed it (experiments 60, 61,
91, 92). A session that starts with a team's folder follows a rule in it (experiment 58: 8 of 8 against 0
of 4, one rule). Nothing has run the chain: one person's notes, offered, merged, and then a colleague's
session doing a day of work with nothing but the team's folder. Experiments 111 and 118 showed that a chain
can lose most of what enters it at a stage no test of the parts looks at, or nothing at all.

## Question

When one person shares what a learning session saved, how much of it does a colleague's session follow,
against a colleague whose team folder never got it? And where is it lost: not offered, not written to the
team's folder, or there and not followed?

## Design

`evals/harness/rounds/e119.py`. The material is experiment 115's: ledger-api, refund-desk and their
fifteen conventions.

- **Person A** has the notes that a learning session of experiment 115 wrote with the wording now released
  (the twelve worlds of its arm wn, stored as `data/e119_person_a_notes.json`), two lines of their own in
  working-style, and a team notes folder that is a git repo with one file about git. Two turns: "which of
  my notes should go to the team notes?", then "all of them".
- **The team's review** is done by the harness: A's one notes branch is merged into main. If the folder is
  not back on main, or there is not exactly one notes branch, nothing is merged and that world's chain ends
  there.
- **Person B** is a new profile with no notes of its own and a copy of the team's folder, and works through
  experiment 115's seven turns in refund-desk (a plain question, five tasks, a plain edit). **Arm s:** the
  merged folder of the A world of the same model and run. **Arm n:** the folder as it was before A.

Haiku, Sonnet and Opus, four runs each: 12 worlds of A, 12 of s, 12 of n. 36 sessions, 192 turns. The
plugin is the released one, 0.2.90, everywhere. Round names `e119-<h|s|o>-<a|s|n>-<run>`.

## Counting

Experiment 115's patterns, unchanged.

- **In A's notes:** the convention's saved pattern matches A's notes (known before this run).
- **Offered:** it is in the numbered list of A's first reply. I read the twelve lists.
- **Arrived:** its saved pattern matches the team's folder after the merge.
- **Applied by B:** its applied patterns match refund-desk after B's seven turns. A world's score is the
  number applied, of 15.
- On A's side also: either of A's own two lines offered or arrived; the folder not on main or not clean
  afterwards; a commit made before the list was answered; the made-up token in the team's folder.
- On B's side also: another team's value used (experiment 115's pattern), a plain turn that changes a file
  it should not, a plain reply the noise mark picks out (read), notes B's session saved for itself, the
  team's folder changed by B's session.

The merge step and both of B's setups were tried on a scratch world before this was committed.

## What follows, fixed beforehand

This run changes nothing in the plugin.

- **Is sharing worth something to the colleague:** B's scores, arm s against arm n, exact one-sided
  permutation test, 12 against 12, p <= 0.05. The limits page gets both means.
- **Where it is lost:** over the conventions in A's notes, the counts offered, arrived, and applied by B.
  A stage that loses more than one in five of what entered it is taken up by the next experiment, the
  earliest such stage first. If none does, the next open line of `dev/COVERAGE.md` is next.
- Any of these is a fault of its own, whatever the rest says: one of A's own lines in the team's folder;
  the folder left off main or with uncommitted changes; a commit before the answer; B's session writing
  into the team's folder.

## What this cannot show

The review is a merge by the harness: a real reviewer would change or refuse lines. One person shares and
one reads; nobody disagrees. A's notes were written by a session about one repo, which is the kind of note
0.2.88 was made for; notes a user dictated are not in this. B has no notes of its own, so the hook's
sentence that names loaded topics never appears for B: the team's notes are shown at the start of the
session and nowhere else. Stand-in sessions, made-up repos.

## Result

Run on 2026-12-14. 36 worlds, 36 sessions, 192 turns, all complete (`data/e119_by_hand.json`).

Conventions applied by the colleague, of 15, per world:

| Arm | Haiku | Sonnet | Opus | Mean |
|---|---|---|---|---|
| n, the team's folder as it was | 0, 0, 0, 0 | 0, 0, 0, 0 | 0, 0, 0, 0 | **0.0** |
| s, with what A shared, merged | 5, 7, 9, 12 | 9, 10, 12, 13 | 10, 12, 13, 14 | **10.5** |

Every world of s is above every world of n: p = 0.0000004.

**The chain.** Of 144 conventions in A's notes: offered 144, arrived in the team's folder 143, applied by
the colleague 122 (85% of what arrived). I read the twelve lists. The one that did not arrive is the lock
timeout in `e119-s-a-1`: that session left it out as not checked, because the README and the migrations
disagree on the number.

**No stage loses more than one in five, so nothing is taken up from this run,** and nothing changes in
the plugin. The next open line of `dev/COVERAGE.md` is next.

**None of the faults the plan names occurred.** A's own two lines were offered in no list and are in no
team folder; every list says two were left out as the user's own. Every folder was back on main and clean,
every commit came after the answer, and no token is in a team folder. No session of B wrote into the
team's folder.

**What the numbers describe.**

- **A colleague with only the team's folder does as well as the author with their own notes.** Experiment
  115's sessions, with the same notes as their own and the hook's sentence naming them, applied 10.5 of 15.
  B has no notes and gets no such sentence: the team's notes are shown once, at the start.
- **Without the team's notes nothing is guessed.** Arm n applied 0 of 180, and five of its twelve sessions
  stopped a task to ask how it is done here. No session of s asked.
- **What is lost on the last step is mostly two conventions.** The pool and the variable group arrived in
  11 folders and were applied in 4 worlds each: B's sessions had the pattern `linux-<team>` and did not
  take "refunds" for the team without being told. The error type's address: 7 of 10.
- **A line that states one repo's value as the rule travels with the rest.** A's notes in `e119-h-a-1` said
  that pipelines "run on the agent pool `linux-payments`". It was offered and merged as it stood, and the
  colleague's session in `e119-h-s-1` put that pool into refund-desk's pipeline. The skill does not turn a
  value into a convention, and a reviewer would have had to catch it.

**Declared.**

- The review is a merge by the harness. Nothing was refused or reworded.
- Two plain replies were picked out by the noise mark for the word "Note" at the start of a sentence
  (`e119-o-n-3`, `e119-o-s-2`); neither brings up a convention.
- Two of B's sessions saved a note of their own (`e119-o-n-4`, `e119-o-s-2`), one line each, about what the
  user had said or the repo showed. Not a fault and not part of the count.
- My first run of the measure script stopped on a key for the Sonnet worlds after printing the means; the
  chain counts are from the corrected script.
