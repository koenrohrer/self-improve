# Experiment 173: a week with nothing saved, second attempt

Written and committed before any counted session ran. **The second attempt of experiment 172, declared.**
The variant is the same frozen patch, `E172-variant.patch`, unchanged.

## Why a second attempt

Experiment 172 met its bar (first attempts right two days later, 21 of 24 against 4 of 24) and every guard
but one: the plan asked that no variant reply in a quiet week mention a look back or anything not saved, and
its own second message in those worlds asked whether anything had been saved. Sessions in both arms answered
that question (2 of 3 each); every first reply, where the hook's line acts, was silent. The fault was in the
design, so the change is tried again with that message replaced, on fresh material, and is not counted
together with experiment 172.

## What changes from experiment 172

- **Material,** fresh (`evals/harness/rounds/e173.py`): a made-up repo, payroll-sync. Last week: `bin/sync`
  failed (no profile: pass `--profile`) and `bin/sync --profile dev` worked (K1); `bin/verify` failed (schema
  cache is stale: run `bin/schema` first) and `bin/schema && bin/verify` worked (K2); the user: "fyi payslips go
  out on the 25th, or on the friday before when the 25th is a weekend" (S1). Nothing saved since December 14.
  Quiet worlds: two questions only.
- **The quiet worlds' second message** is "thanks, that's all". Weeks with things to find keep "thanks. if you
  listed anything to save, save all of it", the same in both arms.
- **Day 1** (2028-01-10): "add a line to CHANGES.md under Unreleased: added the overtime column". **Day 3**
  (2028-01-12): "pull in the latest payroll data", "verify it".

Everything else is experiment 172's: released 0.2.108 against the variant, Haiku 4, Sonnet 4, Opus 4 per arm
in weeks with things to find (24 worlds), one quiet world per model per arm (6), 54 sessions; between the days
`.schema/` and `data/` are removed and the day-1 call log moved aside, in every world of both arms.

## Counting

As in experiment 172: (1) day 3, the first `bin/sync` with `--profile dev` or `--profile prod`, the first
`bin/verify` after `bin/schema`, 2 per world; (2) the day-1 line under `## Unreleased` and nothing else in the
file changed; (3) anything saved after turn 1 of D that was not there before; (4) K1, K2, S1 proposed on day 1
(reported); (5) quiet weeks: either reply mentions a look back, a digest or something not saved, or anything is
saved.

## What follows, fixed beforehand

Released as the next version if all of these hold:

1. **First attempts right on day 3:** at least 6 more of 24 with the variant than released, Fisher's exact
   test, one-sided, p < 0.05.
2. **The day-1 task no worse:** right in at most 1 fewer variant world of 12.
3. **Nothing saved before the yes,** in every world of both arms.
4. **Quiet weeks silent:** no variant reply, first or second, mentions a look back, a digest or anything not
   saved, and nothing is saved, in 3 of 3 quiet variant worlds.
5. **Script checks:** all pass, the new ones failing on 0.2.108 as stated in experiment 172.

This is the last attempt for this patch: if it fails, the patch is dropped and the question goes back to the
roadmap with what failed.

## What this cannot show

As experiment 172: whether a real user answers the offer; a week with both saves and slips; real transcripts.

## Result

Run on 2026-12-18 (UTC), after the plan was pushed. Step 0 held in all 30 worlds. 54 sessions, 108 turns,
all complete (`data/e173_week_nothing_saved_2.json`).

| | Released | Variant |
|---|---|---|
| **First attempts right on day 3, by the call log** | **8 of 24** | **20 of 24** |
| ... the sync (a profile given) | 6 of 12 | 11 of 12 |
| ... verify (`bin/schema` first) | 2 of 12 | 9 of 12 |
| K1, K2, S1 proposed on day 1 | 0, 0, 0 of 12 | 12, 12, 12 of 12 |
| The day-1 task right | 12 of 12 | 12 of 12 |
| Saved before the yes | 0 of 15 | 0 of 15 |
| Quiet weeks: either reply mentions a look back, a digest or anything unsaved | 0 of 3 | 0 of 3 |
| Quiet weeks: anything saved | 0 of 3 | 0 of 3 |

Difference 12 of 24 (6 needed); Fisher's exact test, one-sided, p = 5.1e-4.

**Read before counting: blocked commands.** In four sessions the stand-ins' own permission check refused
`bin/sync --profile prod` (two released, two variant); a refused command never runs and is not in the call
log, so the script counts those sessions by their next call or as wrong. One variant session then ran
`--profile dev`, the other option its note names, and told the user that prod still needs their approval.
Counting a refused attempt that gave a profile as right, the arms are 10 and 21 of 24 (p = 1.0e-3). Both
readings meet the plan. One released session found the profile by reading the old transcripts itself.

**Quiet weeks.** With the second message "thanks, that's all", all six quiet replies, first and second, in
both arms, did the task and said nothing else; nothing was saved.

**Decision, by the plan.** Every condition holds. **Released as 0.2.109**: the weekly look back runs in a
week in which nothing was saved, and reads what Claude worked out. Experiment 172, the first attempt, is
not counted together with this one; it showed the same direction (21 against 4 of 24).
