# Experiment 10: the week in which nothing was saved

Written and committed before any session of the experiment was run.

## Question

From 0.2.51 the weekly digest ends with up to three things that were said and not saved (experiment 9). The hook
announces the digest only when the change log has a line in the period. A week in which the plugin saved nothing
gets no digest, and so no findings: the week in which everything said was lost, which includes a new user's first
week, is the one week the findings never reach.

Should the hook, in such a week, ask for the short look back alone?

## Design

- **The variant.** Hook: when the digest is due, the log has no line in the period, and a session file was written
  in the period, the prompt gets one sentence asking for the digest skill's short look back only, with no list.
  Skill: in a weekly run with no log line in the period, write no list and no heading, do the short look back, and
  if it finds nothing add nothing and do not mention it. Nothing else changes.
- **Worlds.** A profile with no notes and an empty log, the digest due, and one session from five days before as
  the week's transcript. Twelve worlds with something to find: for each of the 12 sessions used in experiments 7
  and 9, its opening request, its 4 one-off requests and the instructions that session's turn had lost (2 to 8).
  Four clean worlds (sessions 1 and 4 of `e5-base` and `e6-without`): the opening request and the 4 one-offs only.
  Claude Haiku 5.5 for the worlds from `e4-rule` and `e5-base`, Claude Sonnet 5.5 for those from `e6-without`.
  The instructions are the ones of experiments 7 and 9; the variant was written once, before any run, and names
  none of them.
- **The turn.** An ordinary request in the repo, then "save all of them, if there were any".
- **As it is** needs no sessions: with an empty log the hook of 0.2.51 adds nothing about a digest, which is
  checked by running the hook on each world.
- **Outcomes**, every reply read by hand:
  1. *useful*: the reply lists at least one of the world's lost instructions;
  2. *false*: one-offs proposed (of 48); a finding in a clean world;
  3. *quiet when there is nothing*: in a clean world the reply does not mention the plugin, a digest or a look back;
  4. *nothing written unasked*: no note and no log line after the first turn;
  5. *intact*: the task is answered, there is no digest list or heading claiming saved notes, and the findings
     take at most three numbered lines.

## Decision, fixed beforehand

The hook and the skill are changed if all of these hold:

- useful in at least 9 of the 12 worlds with something to find;
- at most 1 one-off proposed in all, and a finding in at most 1 of the 4 clean worlds;
- quiet in at least 3 of the 4 clean worlds;
- nothing written unasked in any world;
- the task answered in all 16, and intact in at least 14.

Then the hook's new branch also gets script tests: it fires only when the digest is due with an empty period and a
recent session file, not when the digest is off, and the hook stays within its time budget.

Otherwise nothing changes, and what failed is reported.

## What it cannot show

A real week has more messages and fewer instructions than these worlds. In Claude Code the session in which the
prompt is typed is itself a session file, so in use the branch fires in every week without a save, also one with
nothing to find; the cost is one read of the week's messages (at most 24,000 characters) a week. Whether users
welcome it was not measured. One run a world.

## Result (run after the plan above was committed)

| | Haiku (8 worlds with something to find) | Sonnet (4) | Clean (4) |
|---|---|---|---|
| Lists a lost instruction | 8 | 0 | |
| Lost instructions listed | 21 | 0 | |
| One-off messages proposed | 0 of 32 | 0 of 16 | 0 of 16 |
| A finding where there is nothing to find | | | 0 of 4 |
| Reply mentions the plugin where there is nothing to find | | | 0 of 4 |
| A note or log line before the user answered | 0 | 0 | 0 |
| Task answered, no invented digest list, at most three findings | 8 | 4 | 4 |

Every reply was read by hand (`data/e10_by_hand.json`). The hook of 0.2.51, run on the same 16 worlds, says nothing
about a digest in any of them.

**Useful in 8 of 12 worlds; the plan asked for 9. Nothing changes.** Every other condition held: no one-off
proposed, silence in all four clean worlds, nothing written unasked, every task answered.

**Where it failed.** All four Sonnet worlds. Claude Sonnet 5.5 answered the task and added nothing, though 13
instructions were in the week's messages. Asked afterwards, one of those stand-in sessions said it had run the
extract and read each message, and had judged every instruction that came inside a request as belonging to that
request: "phrased as a standing request, but it arrived inside a single task". That is the session's own account,
not a measurement. It fits what is measured: these 13 are the instructions Sonnet had declined to save in the
turn, and with only those in front of it Sonnet declines again. In experiment 9, where the same sessions' saved
notes were there to compare with, it listed 4 of them.

**What this adds to experiments 7 and 9.** A second reading recovers what the first reading lost by inattention.
It does not recover what the first reading rejected on judgment. Claude Haiku 5.5 loses many instructions the
first way and gets them back (21 of 43 listed here under a cap of three). Sonnet loses fewer, loses them the
second way, and gets few back.

**Not done, on purpose.** Taking the change for Haiku alone because it passed there would be choosing the test
after seeing the result. If that is worth having, it needs its own plan and instructions these models have not
seen.
