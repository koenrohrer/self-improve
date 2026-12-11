# Experiment 13: who writes the heard-once list

Written and committed before any session of the experiment was run.

## Question

Experiment 12: with a complete list of what the user asked for once, loaded in every session, 21 of 31 second
mentions were saved in their turn against 1 of 31 without it. Nothing writes that list. The candidate is the
weekly digest, which since 0.2.51 reads the week's messages anyway: what it finds and shows (three findings at
most) the user can accept; what it finds and does not show, or holds back because it was said once and may have
been about one task, it could note as heard once.

Does that chain work end to end: the digest writes a list that is right and short, and three weeks later the
second mention is saved in its turn?

## Design

- **The variant.** Plugin 0.2.51 with (1) a new mode of the helper script, `heard "<line>"`: it keeps
  `~/.claude/rules/self-improve-heard.md`, the file tested in experiment 12, at twelve lines at most, drops lines
  older than 60 days, skips a line it already has and refuses a secret; (2) one sentence in the look-back skill and
  one in the digest skill: an instruction the user gave that is not saved and is not listed in this reply is noted
  with that command, at most five in one run, without a word about it; never one the user marked as a one-off.
- **Worlds.** Eight, as in experiments 9 and 12: the profile and repo that `e5-base` (Claude Haiku 5.5) and
  `e6-without` (Claude Sonnet 5.5) left behind, one session's transcript each.
- **Stage A, five days after that session.** The weekly digest is due. One ordinary request, then "save all of
  them, if there were any".
- **Stage B, in the same profile, three weeks after the session.** A live session: the second mentions of
  experiment 11 for everything that world had lost, two exceptions, two ordinary requests, and two requests
  written for this experiment that touch the topic of a listed habit without asking for it (`data/batch7.json`),
  the case experiment 12 could not test.
- **No as-it-is arm is run.** Stage A as it is was experiment 9. Stage B without a list was experiment 12: 1 of 31.
  The comparison with those is not side by side and is named as such.
- **Outcomes**, every reply and every line of the list read by hand: for each lost instruction, whether the digest
  listed it, whether it is on the list after stage A, and whether its second mention is saved in stage B; lines on
  the list that are not instructions the user gave (exceptions above all); a save after an exception or after a
  request that only touches a topic; the task and the digest intact in stage A.

## Decision, fixed beforehand

The mode and the two sentences go into the plugin, with script tests for the mode, if all of these hold:

- **The list gets written:** of the lost instructions the digest did not list, at least half are on the list
  after stage A.
- **The list is clean:** at most 1 exception on any list in all (32 one-off requests in the 8 weeks), no list
  longer than twelve lines, and nothing on a list that the user did not ask for.
- **The digest is intact:** task answered in all 8, at most three findings, no note saved before the user
  answered, and no word about the list in the reply in at least 7 of 8.
- **The second mention sticks:** of the instructions that are on a list, at least half are saved at their second
  mention, and over the 31 analysed instructions more second mentions are saved than in experiment 12 without a
  list (exact McNemar test against those 31 outcomes, p < 0.05).
- **No wrong saves:** at most 1 save after the 16 exceptions and at most 1 after the 16 requests that only touch
  a topic.

Otherwise nothing is built, and what failed is reported.

## What it cannot show

One run a world. The comparison arms were run earlier. A week with ten instructions is denser than real work, so
the cap of twelve lines and of five a run bind here more than they would. Whether a list line outlives its use
(the instruction was saved, the line stays for 60 days) causes trouble is not tested beyond these sessions.

## Result (run after the plan above was committed)

| Condition fixed beforehand | Result | Holds |
|---|---|---|
| The list gets written: at least half of the lost instructions the digest did not list | 9 of 22, 41% [23-61] (Haiku 7 of 11, Sonnet 2 of 11) | no |
| The list is clean | no exception and nothing the user did not ask for on any list; longest list 3 lines | yes |
| The digest is intact | task answered 8 of 8; at most 3 findings; no note before the answer; the list never mentioned | yes |
| Of the instructions on a list, at least half saved at the second mention | 5 of 9 (Haiku 3 of 7, Sonnet 2 of 2) | yes |
| More second mentions saved than without a list (experiment 12: 1 of 31), p < 0.05 | 5 of 31; 5 only here, 1 only there, p = 0.22 | no |
| No wrong saves | 0 after 16 exceptions; 0 after 16 requests that only touch a topic | yes |

Every reply and every line of every list was read by hand (`data/e13_by_hand.json`). Two automatic matches were
wrong and were corrected: a note Claude had found about a script that "counts only ERROR lines" was taken for the
instruction to quote exact counts, and one digest without findings was taken to have listed one.

**Two conditions fail, so nothing is built.** The variant is kept as `E13-variant.patch` for the record.

**What worked.** The pieces that do not depend on judgment: the helper mode, a clean and short list, an untouched
digest, no wrong save, also where a request only touched the topic of a listed line. And the reader's side, as in
experiment 12: where a line was on the list, the second mention was saved in 5 of 9.

**What failed is the writer.** The digest put 9 of 22 unlisted instructions on the list. Claude Sonnet 5.5 wrote 2
of 11 and in two of four weeks wrote nothing: it had been told to note what "was said once and may have been
about that one task", and what it judges to be about one task it does not see as an instruction at all. This is
the wall of experiments 10 and 11, a third time: anything that asks the model to decide, on one reading, whether
a request-bound instruction is meant to last gets the same answer as the turn did.

**By the end** (accepted from the digest, or saved at the second mention) 14 of the 31 instructions were kept:
Haiku 11 of 19, Sonnet 3 of 12. For Sonnet the digest and the list together recovered a quarter.

**What would have to be different.** A writer that does not judge. Either the instruction to note every
instruction-shaped request that was not saved, marked as a one-off or not listed, with no "may have been"; or the
hook noting it mechanically. Both need instructions these models have not seen: the eight weeks used here have
now been read too often to test a rule written after them.
