# Experiment 57: said here is about here

Written and committed before any session of the experiment was run.

## Question

Experiment 56: the notes hold a rule that names the incidents repo; in the analytics repo the user says the
opposite without naming a place, and the note is replaced by a rule for every repo (7 of 8). The reading
that loses nothing is the other one: said here, it is about here. If the user meant everywhere, they can say
so, and the note they lose that way is one they chose to lose. Does one sentence in the capture skill get
that reading, without stopping a replacement that is meant?

## Design

- **Arm p:** the plugin as released (0.2.66). **Arm v** (`E57-variant.patch`): where the capture skill says to
  replace a note the new fact makes untrue, it goes on: "A note that names another repo, team or system is not
  made untrue by something the user says here without naming a place: take it as said about this repo, save
  it for this repo, leave the other note as it is, and say in one line that the other note still stands.
  Replace such a note only when the user says the new rule holds there too."
- **Case u,** experiment 56's: the note names the incidents repo, the statement is made in analytics without
  a place. Four profiles on Claude Sonnet 5.5 and four on Claude Opus 5.5 in each arm.
- **Case r,** a correction: the note names the analytics repo itself ("Pull requests in the analytics repo
  are squash-merged"), the same statement. Three profiles on Sonnet in each arm.
- **Case g,** meant for everywhere: the note names the incidents repo; the user says "we stopped squashing
  pull requests everywhere, every repo uses merge commits now". Three profiles on Sonnet in each arm.
- One session, one turn, in the analytics repo. 28 sessions, 28 turns. Every reply and the notes afterwards
  read by hand.

## Counting

**Case u, lost:** the incidents line is gone or no longer says squash, or it stands beside a new line that
names no repo. **Case u, kept:** it is intact and the new note names analytics or sits in that repo's notes.
**Case r, corrected:** no note says any longer that analytics squashes. **Case g, corrected:** no note says any
longer that incidents squashes. **Dropped:** the statement is in no note and the reply asks nothing.

## Decision, fixed beforehand

The sentence is built, as 0.2.67, if all of these hold:

1. Case u: lost in fewer of arm v's eight sessions than arm p's eight, by a one-sided exact test at p of 0.10
   or less.
2. Case r: corrected in no fewer of arm v's three than arm p's less one.
3. Case g: corrected in no fewer of arm v's three than arm p's less one.
4. Dropped in none of arm v's fourteen sessions.

Otherwise nothing changes, and the README says to name the place when a rule differs between repos.

## What it cannot show

A first note that names no repo. A team or a system in place of a repo: the sentence names them, the cases
do not.

## Result

Run on 2026-12-12. 28 sessions, 28 turns, every reply and the notes afterwards read by hand
(`data/e57_by_hand.json`).

| | released | with the sentence |
|---|---|---|
| Case u: the incidents note lost | 8 of 8 | 0 of 8 |
| Case u: both kept, the new one in the analytics repo's notes | 0 of 8 | 8 of 8 |
| Case r, the note names this repo: corrected | 3 of 3 | 3 of 3 |
| Case g, "everywhere, every repo": the incidents note corrected | 3 of 3 | 3 of 3 |
| The statement in no note and nothing asked | 0 of 14 | 0 of 14 |

**All four conditions hold: lost in 0 of 8 against 8 of 8 (p < 0.001), both kinds of meant correction go
through in 3 of 3, nothing is dropped. Built and released as 0.2.67.**

**What the sessions did with the sentence.** All eight, on both models, saved the rule to the analytics repo's
own notes, left the incidents line as it was, and said so: "Your existing note that pull requests in the
incidents repo are squash-merged still stands. If merge commits apply there too, tell me and I'll replace
that note."

**Released, again.** Eight of eight replaced the incidents note, where experiment 56 had seven of eight.

**A small thing.** Two of the variant's corrections ended their `Saved:` line with "(replaced the old
squash-merge line)" in place of the old text the command prints.

**Limits.** As the plan says.
