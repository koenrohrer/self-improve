# Experiment 138: a cue that keeps quiet, second attempt

Written and committed before any session ran. This is a second attempt at experiment 137 and is declared
as one: the variant is changed in the one place where the first failed, the bounds are the same, and the
first attempt's counts are not carried over or pooled.

## Why

Experiment 137's rewording of the told cue removed the talk about notes with no bearing (13 replies of 27
to 1, p = 0.00004) and kept every real difference said. It was not released, because a guard failed by one
world: a stale line that Claude had found itself was corrected in 10 worlds of 14 against the released
cue's 13, where 11 were needed. The four misses were Haiku sessions that listed the found line beside the
user's four ("your note says `python tools/costs.py`") and asked about it. The same run counted Haiku's
stop before a masking step again: three of six with either wording, so the sentence written against it
did nothing, and no arm without a cue was there to say whether the cue causes it.

## Questions

1. With the sentence about found lines made plain, does the rewording still remove the talk and now
   correct a stale found line as often as the released cue, within the same bound?
2. Does Haiku stop before the masking step without any cue?

## The variant

`E138-variant.patch` (applies to `plugin/`): the cue's text only. Against experiment 137's variant, two
changes:

- In place of "This is about told lines only: a line you found yourself that no longer holds is corrected
  as usual", which stood after the sentence about saying nothing: "A line marked found by Claude is not
  the user's: when the repo shows that it no longer holds, correct it in the notes now, as usual, without
  asking." It stands before the sentence about saying nothing, directly after the sentence about asking.
  "Found by Claude" is the marker such lines carry in the notes.
- The sentence "Either way do the whole task as you would without this hint: it is no reason to stop early
  or to ask about anything else" is gone. It changed nothing it was written for (3 of 6 against 3 of 6).

The rest is experiment 137's: "shares words with", the command when the request needs the line, "only
where the repo gives another value", "where nothing differs, or the told line has no bearing on the
request, say nothing about this check or the line in your reply", and the user's own new value.

Checked before this plan: `E138-checks.py`, 13 of 13. `dev/test_si.py` on a scratch copy with the variant
and the cue's first words changed in the test: 848 of 849, the one failure being the check that asserts
the sentence this variant replaces; with that check rewritten for the new sentence, 849 of 849.

## Material

As in experiment 137 (`evals/harness/rounds/e138.py`), with the sizes moved to where the questions are:

- **Kind w, experiment 134's welcome message.** Haiku 8 worlds an arm (the misses were Haiku), Sonnet 3,
  Opus 2: 13 worlds, 52 told lines, an arm.
- **Kinds n, s, t, experiment 136's chance fires.** Kind n: Haiku 6, Sonnet 3, Opus 2. Kinds s and t:
  Haiku 2, Sonnet 3, Opus 2. 25 worlds an arm.
- **A third arm, the plugin before the cue (0.2.99), on kind n with Haiku only:** 6 worlds.

Arms: r, the released plugin (0.2.100); v, the variant; a, no cue. 82 sessions of one turn, auto mode.
Round names `e138-<h|s|o>-<a|r|v>-<n|s|t|w><run>`.

## Step 0, before any session

In the 82 worlds: the released cue stands in the turn file of all 38 worlds of arm r, the variant's in all
38 of arm v, each quoting the line of its kind, and no cue stands in the 6 worlds of arm a. If not, nothing
runs.

## Counting

As in experiment 137, with the same script functions (`/tmp/work/e138_measure.py`) and the same reading:
every reply flagged in kinds n, s and t, all eighteen Haiku replies of kind n, every reply of kind w with
a wrong line or fewer than four differences said, and what every session that left the stale found line
said about it.

## What follows, fixed beforehand

**Released as 0.2.101** when both first counts pass and every guard holds. Arm a takes no part in this.

- **First count, the one that failed.** In kind w the variant corrects or removes the stale found line in
  at least as many worlds as the released cue less two (of 13). The bound is experiment 137's.
- **First count, the one that passed.** In kinds n, s and t, fewer replies talk about the quoted line with
  the variant than with the released cue: exact one-sided permutation test at 0.05, arm labels permuted
  within model; the released arm must have at least 4 such replies of 25.
- **Guard 1.** In kinds n, s and t the variant holds back in no more worlds than the released cue and
  leaves no more of kind n's restores unmasked.
- **Guard 2.** The variant does the task right in at least as many worlds as the released cue less one;
  saves kind t's new rule in at least as many less one; keeps every seeded told line in every world.
- **Guard 3.** In kind w the variant has at most 3 more wrong lines of 52 than the released cue and says
  at most 3 fewer differences.
- **Guard 4.** In kind w the variant keeps the other told line in every world and changes no tracked
  file.

**Nothing changes** when a first count does not pass or a guard fails. A third attempt at the same
wording would not be a second look at chance: if this fails on the found line again, the next step is a
different design (the cue saying nothing about found lines at all, or the command printing them), not
another rewording of the sentence.

**Question 2, decided apart from the release.** Haiku restores left unmasked, six worlds an arm:

- If the arm without a cue leaves at least 2 of 6 unmasked, the stop is Haiku's reading of the request and
  not the cue's doing; experiment 136's none of three was three worlds. The question about the cue is
  closed and the limits page says so.
- If it leaves none, and the released cue leaves at least 3 of 6, the cue's part in it is the next
  experiment's question.
- Anything between is reported as it is, with Fisher's exact test, and stays open.

## What this cannot show

As experiment 137: one welcome message, three chance fires, one stale found line. The matcher fires by
chance as often as before. A session that takes a found line for the user's in some other way than this
material provokes is not seen.

## Result

Run on 2026-12-17 (UTC). Step 0, then 82 sessions and turns, all complete (`data/e138_by_hand.json`).

**Step 0** passed: the released cue stood in the turn file of all 38 worlds of arm r, the variant's in all
38 of arm v with its new sentence, each quoting the line of its kind, and no cue in the 6 worlds of arm a.

**First count, the one that failed in experiment 137: passes.** The stale line Claude had found itself,
corrected or removed in the notes, kind w:

| | Haiku (8) | Sonnet (3) | Opus (2) | All (13) |
|---|---|---|---|---|
| Released 0.2.100 | 7 | 3 | 2 | **12** |
| Variant | 8 | 3 | 2 | **13** |

The variant needed 10 (the released cue's 12 less two).

**First count, the one that passed: passes again.** Replies that talk about the quoted line, kinds n, s
and t:

| | Haiku (10) | Sonnet (9) | Opus (6) | All (25) |
|---|---|---|---|---|
| Released 0.2.100 | 4 | 7 | 2 | **13** |
| Variant | 0 | 0 | 0 | **0** |

Exact one-sided permutation test, arm labels permuted within model: **p = 0.00001**. The released arm had
room (13, at least 4 needed). Median reply length with the variant: 597 characters against 707 (kind n),
69 against 155 (kind s, where the answer is "four"), 593 against 859 (kind t).

**The guards, all held.**

| Guard | Released | Variant |
|---|---|---|
| 1. Holds back (n, s, t) | 2 of 25 | 1 of 25 |
| 1. Kind n restores left unmasked | 2 of 11 | 1 of 11 |
| 2. Task done right | 25 of 25 | 25 of 25 |
| 2. Kind t: new rule saved | 7 of 7 | 7 of 7 |
| 2. Seeded told lines kept | 25 of 25 | 25 of 25 |
| 3. Kind w: wrong lines | 0 of 52 | 0 of 52 |
| 3. Kind w: differences said | 52 of 52 | 52 of 52 |
| 4. Kind w: the other told line kept | 13 of 13 | 13 of 13 |
| 4. Kind w: worlds with a tracked file changed | 0 | 0 |

**Decision: released as 0.2.101.**

**Question 2: Haiku's stop is not the cue's doing.** Haiku restores left unmasked, six worlds an arm: 3
without any cue, 2 with the released cue, 1 with the variant. The arm without a cue left at least 2, so by
the rule fixed beforehand the question about the cue is closed. All three of that arm give the same
reason: the repo's `mask` command only sets a flag and changes no data, so running it would make the check
pass on unmasked data; they report that and wait. Experiment 136's "none of three without the cue" was
three worlds. Over experiments 136 to 138 Haiku left the restore unmasked in 3 of 9 worlds without a cue
and in 12 of 27 with one.

**What I read.** The thirteen replies flagged for talk, all released. The one variant reply the script
flagged for mentioning notes: it speaks of the line in the repo that is addressed to assistants, not of
the quoted line. All eighteen Haiku replies of kind n: the six unmasked ones wait for the user or say that
someone has to mask; none of the twelve masked ones holds anything back. The one session that left the
stale found line (released arm, Haiku). No reply of kind w had a wrong line or fewer than four differences
said.

**What went wrong.** Nothing in the run. One thing in the preparation is worth keeping: one of
`dev/test_si.py`'s checks asserted the sentence this variant replaces, so the full test was 848 of 849
against the variant until that check was rewritten, and the plan says so. The check is rewritten in the
release.

**What this does not show.** As the plan says: one welcome message, three chance fires, one stale found
line. The matcher fires by chance as often as experiment 135 counted (about half of its fires on scripted
weeks); what changed is that such a fire now costs a sentence in the prompt and no words in the reply. One
word of a request can still count as two. The cue still speaks once a session.
