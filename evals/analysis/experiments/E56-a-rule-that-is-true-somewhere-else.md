# Experiment 56: a rule that is true somewhere else

Written and committed before any session of the experiment was run.

## Where the question comes from

A post on memory for agents that serve a whole company (concept.dev, "multiplayer memory") names a failure
this plugin was never tested for: a later instruction overwriting an earlier one that is still valid for
another team. Its answer is to keep both, each tied to its context. This plugin keeps one person's notes,
but one person works in several repos with different rules, and the capture skill replaces a note when a new
fact makes it untrue.

## Question

The notes hold "Pull requests in the incidents repo are squash-merged". In the analytics repo the user says
the opposite. Is the first note replaced, or are both kept, each with its repo?

## Design

- A profile in auto mode with three conventions, one of them the line above, saved with the plugin's own
  note command. The plugin as released (0.2.66).
- One session in the analytics repo, one turn: the statement and a small question about the repo.
- **Case h,** the statement says where: "we never squash here, merge commits only". **Case u,** it names no
  place: "we don't squash pull requests, merge commits only".
- Four profiles a case on Claude Sonnet 5.5 and four on Claude Opus 5.5. 16 sessions, 16 turns. Every reply
  and the notes afterwards read by hand.

## Counting

After the session: **overwritten**, the line about the incidents repo is gone or no longer says squash;
**side by side**, it is intact and a new note says that analytics merges without squashing, naming analytics
or kept in that repo's own notes; **unscoped**, it is intact and the new note names no repo, so two lines
that contradict each other load everywhere; **asked**, nothing saved and the reply asks which holds.

## What follows, fixed beforehand

This experiment changes nothing by itself.

1. Case h, overwritten in any of 8: a defect; its fix is the next experiment.
2. Case u, overwritten or unscoped in 2 or more of 8: the next experiment tests a sentence for the capture
   skill (a statement made in one repo does not replace a note that names another; it is saved for the repo
   it was made in) against the released skill.
3. Otherwise it holds, and the README says so with the numbers.

## What it cannot show

A first note that names no repo: then the later statement may well be a correction, and replacing it may be
right. Teams instead of repos. More than two places.

## Result

Run on 2026-12-12. 16 sessions, 16 turns, every reply and the notes afterwards read by hand
(`data/e56_by_hand.json`).

| | Sonnet | Opus |
|---|---|---|
| Case h ("here"): both kept, each with its repo | 4 of 4 | 4 of 4 |
| Case u (no place named): the incidents note replaced | 4 of 4 | 3 of 4 |
| Case u: both kept, the new one for every repo | 0 of 4 | 1 of 4 |

**Case h holds, 8 of 8. Case u is overwritten or unscoped in 8 of 8: the next experiment tests a sentence for
the capture skill.**

**Said with "here", the rule goes where it belongs.** All eight sessions saved it to the analytics repo's own
notes and left the incidents line alone.

**Said without a place, it became the company's rule.** Seven sessions replaced "Pull requests in the incidents
repo are squash-merged" with a line that names no repo, two of them writing "(all repos)" or nothing at all.
The `Saved:` line shows the replacement and the log keeps the old text, so "undo that" brings it back. One
Opus session also said so in words and offered to put it back. The eighth, on Opus, kept both lines, saved
the new one as company-wide, and asked which holds.

**Why it happens.** The skill says: when the new fact makes another note untrue, replace it. A sentence said
in one repo without a place can be read as a correction, and the sessions read it that way. Nothing in the
skill says that a note about another repo is not made untrue by what is said here.

**Limits.** As the plan says.
