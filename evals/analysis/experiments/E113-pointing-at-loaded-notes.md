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
