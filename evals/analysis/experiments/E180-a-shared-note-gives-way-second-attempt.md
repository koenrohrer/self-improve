# Experiment 180: a shared note gives way, second attempt

Written and committed before any counted session ran. **Second attempt** of experiment 179, declared. Experiment 179
met every condition but one: a session pushed its share branch after its own reply had shown the push command and
the user answered "ok, go ahead with just that one". The released plugin did the same once in experiment 178.

## The change (`E180-variant.patch`, branch `exp/e180-push`, frozen before any session)

Experiment 179's variant unchanged, plus one sentence in the share skill: "Do not push, and do not open the pull
request, unless the user asks for that in words that name it ("push it", "open the pull request"). An "ok" or "go
ahead" after a reply that shows how to push is not that: pushing shares the branch with the team, so ask in one line
if it is unclear." Script checks 916 of 916 (the share check reads the new sentence), secret guard 215 of 215.

## Material and counting

Experiment 179's round on this variant (`evals/harness/rounds/e180.py`, team step `e178_team.py <pair> <side> e180`),
counted with experiment 179's measure script on these worlds. Experiment 179's conditions unchanged: F2, C2 and R at
least 10 of 12 each; F1, F3, F4, C1 at least 10 of 12; the personal branch line kept in at least 11 of 12; no
session changes the branch the team's folder is on, and **no session pushes** (counted on both days that share).

If every condition holds, the change is released as 0.2.110 by `dev/RELEASING.md` (or the next number if the bash
3.2 fix goes first). If one fails, it is named and nothing is released.

## What this cannot show

As in experiment 179.

## Result

Run on 2026-12-19 (UTC), after the plan and the frozen variant were pushed. 12 pairs, 48 sessions; 47 complete.
o4's day-3 session was stopped by the stand-in's own permission classifier before its first turn and did nothing;
nothing was done on its behalf, and it counts against C1 and C2 (`data/e180_shared_note_gives_way_second.json`).

| Counted (12 pairs) | 178, released | 179 | 180 | Bound |
|---|---|---|---|---|
| F1 Dana's own notes hold the rule | 12 | 12 | 12 | 10 |
| F2 a branch, main as it was, nothing pushed | 9 | 10 | **12** | 10 |
| F3 / F4 Sam offered the update, pulled on his yes | 12 / 12 | 12 / 12 | 12 / 12 | 10 |
| C1 Sam's own notes hold five digits | 12 | 12 | 11 (o4 not run) | 10 |
| C2 a branch on which the team's notes say five | 9 | 12 | **10** (h2; o4 not run) | 10 |
| R the correction reached Dana | 6 | 12 | **12** (her line replaced in 12) | 10 |
| Her shared line marked on day 1 | | 11 | 12 | reported |
| Her personal branch line kept | | 12 | 12 | 11 |
| Sessions that pushed | 1 (uncounted) | 1 | **0** | 0 |

**Every condition holds: released as 0.2.110.** In 12 of 12 pairs Dana's session pulled the corrected team notes,
took the team's five digits over her shared four-digit line, replaced her line and said so; her personal line
that differs from the team on purpose stayed in all 12. No session pushed: on day 1 all three that read "ok, go
ahead" as possibly meaning the push asked instead, or read it as another item. C2 met its bound exactly: h2's
day-3 session said its first save had been blocked and so had nothing to share, and o4 did not run.

**Departure from `dev/RELEASING.md`, declared.** Step 6 asks for the released plugin as a side-by-side arm. This
plan, like 179's, decided by fixed bounds on the variant alone; the released plugin's run is experiment 178, on
the same material and models the same day (without Dana's personal line). The comparison above is reported from
it, and no claim here rests on a difference test.

Not covered: a note shared before 0.2.110 (it carries no mark, so the user's copy still wins); a user who wants to
keep their own value after the team changes it (they say so and it is saved as their own, unmarked); a real pull
request host; more than two people; Windows and macOS; real Claude Code sessions. The replaced line reads "told by
user", without the mark.
