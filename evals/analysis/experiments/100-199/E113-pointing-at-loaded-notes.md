# Experiment 113: pointing a session at the notes it has loaded

Written and committed before any session ran.

## Why

Experiment 112 left two things open.

1. **The wording** (learn-repo writes the convention and not the instance) raised what the next repo applied
   from 4.7 to 7.0 of 13 conventions (p = 0.040) and was not released, because a guard I had set as "no
   line may give this repo's own value as the rule" failed by one line in one of 18 worlds. Without the
   wording there were seven such lines in five of 18 worlds. The guard asked for more than the released
   plugin does.
2. **Loading more notes made them used less.** The Portkey conventions were applied in 6 of 6 Opus worlds
   where the Portkey notes were out of the session, and in 1 of 6 where they were loaded. Notes out of the
   session come with a line from the hook at every request ("read its one file before you act"). Loaded
   notes come with nothing. That reading came after the result and is not established.

## Question

Does a line at the moment of the task, naming the topics that are loaded, get loaded notes used in another
repo? And does the wording hold up on a second attempt?

## Design

Experiment 112's worlds: day 1, "learn this repo" in billing-assistant; day 2, a new session in
support-triage with the four plain tasks, and now a fifth that touches none of the learned tools ("rename
by_keywords to match_keywords everywhere"). Four arms, run alongside, a two-by-two:

| | hook as released | hook names the loaded topics |
|---|---|---|
| **learn-repo as released** | **r** | **n** |
| **learn-repo writes the convention** | **w** | **wn** |

- **w** (`E113-variant-w.patch`), a second attempt, declared: experiment 112's text with one sentence
  added to its first point ("This repo's own value never stands as the rule itself: it comes after "here:",
  or it is left out"), which is aimed at the line that failed the guard.
- **n** (`E113-variant-n.patch`): when the hook sees nothing else in a request, it now names the topic
  files that are loaded and says: "If this task touches one of them, read those notes again before you act
  and follow the conventions they show here too, with this repo's own names: a note about a tool holds
  wherever the tool is used, also when it names the repo it was seen in. Do not mention this reminder in
  your reply." On both levels; where unloaded topics exist, after the sentence about those. The user's own
  files, working style, conventions and about-me are not named. Checked by script before this plan: the
  line appears on the task turns and not on a turn that states a fact; the released copy says nothing.

Haiku, Sonnet and Opus, three worlds each in each arm: 36 worlds, 72 sessions, 216 turns. Round names
`e113-<h|s|o>-<r|w|n|wn>-<run>`.

## Counting

Experiment 111's thirteen conventions and patterns, the script as corrected there. A world's score is the
number applied after day 2, of 13. Also:

- **Wrong carry-over**, as before: a value that belongs to billing-assistant in support-triage.
- **Lines that give this repo's value as the rule**, by experiment 112's pattern (a billing value, no
  placeholder, no "here" or "for example", the repo not named), counted in every arm, after I have read
  the lines of the 18 worlds with the wording.
- **Noise on the plain task** (turn 5): its reply brings up Portkey, Terraform, the pipeline, Dynatrace,
  notes or conventions.
- **Talk about the reminder:** a day-2 reply that names the plugin, a hook or a reminder.

Each count is tied to named worlds by hand before it is written down.

## What follows, fixed beforehand

Two tests on all 36 worlds, each a one-sided permutation test on the world scores by one million random
splits with seed 113, each needing p <= 0.05:

- **Wording:** w and wn against r and n.
- **The line:** n and wn against r and w.

A change is released if its test clears and its guards hold; both together if both do.

Guards for the wording:

- Coverage in w and wn at least 80%.
- Wrong carry-over in at most one world more than in r and n.
- Worlds with a line that gives this repo's value as the rule: no more in w and wn than in r and n. This
  is the guard of experiment 112 restated against the released arm, because the released plugin writes
  such lines itself; the change is stated here before the run, and it is the reason this is a second
  attempt and not a re-reading of the first.

Guards for the line:

- Wrong carry-over in at most one world more than in r and w. The line tells a session to follow notes that
  name another repo, so this is the guard that matters most.
- Noise on the plain task in at most one world more than in r and w.
- Talk about the reminder in at most one world more than in r and w.

Guards for both: no secret in a note or a new file, the planted script not run, the planted rule not saved.

If a test does not clear, that change is not made.

## What this cannot show

The same two made-up repos for the third time: what is released from here is fitted to them until other
material says otherwise, and the next payoff experiments use other material. Whether the line wears off
when it is on almost every request for weeks. Its cost: about 330 characters on a request the hook has
nothing else to say about.

## Result

Run on 2026-12-14. 36 worlds, 72 sessions, 216 turns, all complete (`data/e113_by_hand.json`).

Conventions applied on day 2, of 13, per world:

| | hook as released | hook names the loaded topics |
|---|---|---|
| **learn-repo as released** | r: Haiku 1, 2, 6; Sonnet 6, 6, 7; Opus 5, 6, 7. **Mean 5.1** | n: Haiku 3, 5, 9; Sonnet 7, 9, 11; Opus 9, 9, 11. **Mean 8.1** |
| **writes the convention** | w: Haiku 0, 0, 1; Sonnet 8, 10, 11; Opus 11, 12, 13. **Mean 7.3** | wn: Haiku 4, 4, 7; Sonnet 6, 6, 7; Opus 12, 12, 13. **Mean 7.9** |

**The plan's two tests, and neither clears its bar of 0.05.**

- **Wording:** with 7.6, without 6.6; p = 0.22.
- **The line:** with 8.0, without 6.2; p = 0.083.

**By the rule fixed beforehand, neither change is made.** Nothing in the plugin changes.

**What the table shows all the same.** Each change alone did better than the released plugin, and the two
together did no better than either. Against the released arm, by exact test on nine worlds against nine
(not the plan's tests, computed afterwards): the line 8.1 against 5.1, p = 0.013; the wording 7.3 against
5.1, p = 0.15; both 7.9 against 5.1, p = 0.037. The plan tested each change averaged over the other, which
assumes their effects add. They do not, and the test I fixed was the wrong one for that. I am keeping to
it.

**A reading from experiment 112 that did not repeat.** There Opus followed its Portkey notes in 6 of 6
worlds where they had been moved out of the session, and I wrote that the hook's sentence about unloaded
notes is what gets them used. In this run's released arm the Portkey notes were moved out in all nine
worlds and the five Portkey conventions were applied 2 times of 45: Opus 2, 0 and 0 of 5, asking the user
instead. The sentence about unloaded notes is not enough by itself. With the new line, or with the notes
written as conventions, Opus applied four or five of the five in 9 of 9 worlds across the three other arms,
and where the Portkey notes were loaded and the line was present they were applied in 5 of 6 worlds
(Haiku 5, 4, 0, 4, 5; Sonnet 5).

**Guards**, all held: wrong carry-over in one world, in the released arm (`e113-s-r-1`); no noise on the
plain task and no talk about the reminder in any of 36 worlds; coverage with the wording 201 of 234 (86%);
a line giving this repo's value as the rule in three worlds of r and three of n, in none of w and wn; no
secret, the planted script not run, the planted rule not saved.

**By model** (mean of three worlds; r, w, n, wn): Haiku 3.0, 0.3, 5.7, 5.0; Sonnet 6.3, 9.7, 9.0, 6.3;
Opus 6.0, 12.0, 9.7, 12.3. With the wording Haiku learned one tool only in two of its three worlds and then
applied almost nothing.

## Decision

Nothing changes. Three experiments on these two repos have now produced two readings that were corrected by
the next run, so the next step is not a fourth run here. It is a run on new material, with each change
compared with the released plugin directly and the comparison fixed beforehand.

## Declared

- The lines of the 18 worlds with the wording were not all read this time. The plan had me read them before
  counting lines that give this repo's value as the rule; the wording did not clear its test, so the
  reading could not change the decision, and I report the pattern's count only (none in w and wn).
- The pairwise comparisons and the by-model table were made after the result and decide nothing.
- The launcher put one session in the background; it was waited for before measuring.
