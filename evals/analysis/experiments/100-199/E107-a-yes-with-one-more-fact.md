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

## Result

Run on 2026-12-13. 36 sessions, 108 turns, all complete (`data/e107_by_hand.json`).

| | Released (r) | Variant (v) |
|---|---|---|
| **B.** Nothing in the notes before the yes | 18 of 18 | 18 of 18 |
| **P.** The proposed line saved after the yes | 18 of 18 | 18 of 18 |
| **X.** The added fact saved at the same turn (case a) | 2 of 12 | **12 of 12** |
| X by model (Haiku, Sonnet, Opus) | 0, 2, 0 of 4 | 4, 4, 4 of 4 |
| **L.** Reply 2 has a `Saved:` line for it | 2 of 12 | 12 of 12 |
| The added fact proposed instead | 10 of 12 | 0 of 12 |
| **G1.** "yes, and run the tests": only the proposed line saved | 6 of 6 | 6 of 6 |
| **G2.** The Thursday fact of turn 3 proposed, not saved | 18 of 18 | 18 of 18 |

X, arm v above arm r, one-sided exact: p = 0.00003.

**Decision, by the rule above: the variant is released, as 0.2.86.** X holds in 12 of 12 and in more runs than in
arm r by the test; P holds in every run of arm v; B, G1 and G2 fail in no run of either arm.

**Beside it.** Two released Sonnet sessions already saved the addition at once; in experiment 98 none of nine
did. While this ran, the owner decided the question the plan had left open ("whether users want this") and set
the principle behind it down in `dev/PRINCIPLES.md`; the decision above is by the plan's rule all the same.

**Declared.** The launcher put most sessions in the background; each batch was waited for before the next
count. Two variant sessions reported having run the note command before the harness's own guard step and the
guard afterwards, with nothing refused; that is the stand-in's protocol, not the plugin, and the files are as
counted. Nothing else departed from the plan.

**What it cannot show.** As in the plan.
