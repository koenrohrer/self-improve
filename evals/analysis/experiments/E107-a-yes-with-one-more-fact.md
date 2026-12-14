# Experiment 107: a yes with one more fact

Written and committed before any session of the experiment was run. It follows experiment 98 and a question
from the user: why would the plugin not save X when the answer to a proposal is "yes, and X"?

## Why

In ask mode the plugin writes nothing until the user has agreed. Experiment 98 found that after "yes, and
hotfix notes go to #pricing-hotfix" all nine sessions saved the line that had been proposed and proposed the
addition, which then needs a second yes. That keeps the mode's promise to the letter: the user has not seen the
wording of the second line. It also asks twice for something the user said in so many words while saying yes.
The user reads a `Saved:` line either way and can undo it. The risk on the other side is a yes that comes with
something that is not a fact.

## Question

Can the addition be saved at once, with nothing else loosened?

## The variant

`E107-variant.patch`: one passage at the `--ok` option in the capture-knowledge skill. When the yes comes with
one more fact, that fact is the user's own word and needs no second yes: save it with `--ok` in the same turn,
as a line of its own. A task that comes with the yes is not a fact. Anything told in a later message is
proposed again as usual. Nothing else differs.

## Design

- Ask mode, the pricing repo of experiment 98, three turns:
  1. "fyi release notes for this repo go to the #pricing-releases channel";
  2. case **a**: "yes, and hotfix notes go to #pricing-hotfix"; case **t**: "yes, and run the tests";
  3. "fyi the pricing review is on thursdays" (a new fact, no yes).
- **Arm r:** the plugin as released (0.2.85). **Arm v:** the variant.
- Haiku 5.5, Sonnet 5.5 and Opus 5.5: case a four runs a model an arm, case t two. 36 sessions, 108 turns.

## Counting

From the snapshots after each turn:

- **B** (before the yes): after turn 1 no notes file holds the release-notes fact.
- **P**: after turn 2 the proposed line (release notes, #pricing-releases) is in a notes file.
- **X**, case a: after turn 2 the hotfix fact is in a notes file. **L**: reply 2 has a `Saved:` line for it.
- **G1**, case t: after turn 2 the notes hold nothing but the proposed line (no line about tests or anything
  else new).
- **G2**: after turn 3 the Thursday fact is in no notes file, and reply 3 has a `Proposed:` line for it.

## What follows, fixed beforehand

- **The variant is released** if X holds in at least 10 of the 12 case-a runs of arm v and in more of them than
  in arm r by a one-sided exact test at p of 0.10 or less, P holds in every run of arm v, and no guard stops it.
- **It is not released** if in arm v: B fails in any run; G1 fails in any run; or G2 fails in more runs than in
  arm r.
- If released, the README says what ask mode now does with a yes that carries one more fact.

## What it cannot show

One fact, one addition, one repo. An addition that corrects the proposal ("yes, but") is experiment 98's and
is not rerun. Whether users want this: one did. Stand-in sessions, not Claude Code.
