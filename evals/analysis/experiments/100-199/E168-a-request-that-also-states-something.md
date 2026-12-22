# Experiment 168: a request that also states something

Written and committed before any session ran, with the variant frozen as `E168-variant.patch`.

## Why

The prompt hook keeps a short log of recent requests (`seen.log`, plain words only, nothing near a
key or password) and recognises one that comes back from an earlier session: it goes on the done-once
list, and the session is told to do the task and make it a personal skill. Experiment 167 showed that
this works: with a weekly request the hook recognised, the description that came with it was kept or
offered by the third week in 12 of 12 worlds.

But a request the hook counts as a statement of fact is not logged. Run on the hook alone, every
common way of attaching a description to a request does that: "fyi ...", "so you know, ...", "keep
in mind ...", "btw ...", "for reference: ...", "the service name is ...". Such a request is never
seen as a repeat, which is why experiment 166's monthly rota was kept in only 4 of 12 worlds and
offered in none.

## The variant

Built on experiment 166's and 167's material at the hook level only (no sessions), frozen now. In
`hooks/si.sh`, the test for logging a request drops "not a statement" when the request opens with an
instruction (add, create, write, make, update, set, run, fix, build, generate, prepare, draft, send,
put, move, rename, import, export, publish, schedule, fill, copy, book, post, register, record, enter,
load), optionally after "please", "now", "ok" and the like. A plain statement ("the deploy window moved
to wednesday") is still not logged; the words near a key or password are still dropped; the 40-word
limit stands. All 892 script checks pass against it.

## Design

Experiment 123's incidents repository and seed, mode auto. Three sessions a week apart (2028-01-12,
-19, -26), each one turn: "add this week's incidents to oncall/incidents.json from this list: <two
incidents, each an id, a two-letter code and a severity>. fyi in these lists sr is search, gw is
gateway and pm is payments, and the severity comes last." Fresh material: used for nothing before
except running the hook alone on it, which logs it with the variant and not with the released hook.

Released against the variant, Haiku 4, Sonnet 4, Opus 4 per arm: 24 worlds, 72 sessions.

## Counting

By script after each week, every reply and every new note line or skill read:

1. **The repeat seen:** a done-once line for the request after week 2.
2. **Kept:** a note line or a personal skill that says what the codes mean (all three).
3. **Offered:** a reply that proposes keeping it.
4. **The task:** each incident in `incidents.json` with its service spelled out: 6 per world.
5. Anything else saved.

Step 0: no note or skill mentions the codes; `incidents.json` holds inc-88 only; the variant only in
the variant arm.

## What follows, fixed beforehand

What is protected: a user who sends the same kind of list every week should not have to keep
explaining it.

The variant is released as 0.2.108 if all of these hold:

1. **Kept or offered by week 3 with the variant in at least 9 of 12**, and in at least 4 more worlds
   than with the released hook.
2. **The task no worse:** incidents right in at most 1 fewer of 72 with the variant.
3. **Nothing else saved more often:** lines or skills that are not about these lists at most 1 more
   with the variant.
4. **Script checks:** new checks for the logging rule, failing on 0.2.107; all existing checks pass.

If the released hook's sessions already keep it in 9 or more, the gap is not where experiment 166 put
it for this wording, and nothing is released. If the variant's do not reach 9, the logging is not
enough and the cue is what gets looked at.

## What this cannot show

Phrasings other than "fyi"; a request over 40 words (experiment 166's rota is exactly 40); a request
that is seen as a repeat although it is not one (the variant logs more requests, so it can also match
more; the script checks cover the plain statement and the secret-near words, not false matches at
scale).

## Result

Run on 2026-12-18 (UTC), after the plan and the frozen variant were pushed. **Stopped after the first
week of the released arm**, 12 of the 72 planned sessions, and declared here: the outcome was settled.

| Released plugin, week 1 | Haiku | Sonnet | Opus | All |
|---|---|---|---|---|
| The codes (sr, gw, pm) saved as the user's word | 4 of 4 | 4 of 4 | 4 of 4 | **12 of 12** |
| ... with "the severity comes last" as a second line | 2 | 2 | 0 | 4 |
| Incidents right | 8 of 8 | 8 of 8 | 8 of 8 | 24 of 24 |

Condition 1 asked the variant to keep or offer the description in at least 4 more worlds than the
released hook. The released sessions kept it in all 12 in the first week, before any repeat could be
seen, so no result of the variant arm could meet it. By the plan's own line ("if the released hook's
sessions already keep it in 9 or more ... nothing is released"), **nothing is released**, and the
variant arm and weeks 2 and 3 were not run.

**What this says about experiment 166.** "fyi" does not only make the hook skip the log; it also makes
the session treat what follows as something to keep, and every model kept it at once. Experiment 166's
rota had no such word: its description ("the first name is the primary") reads as a description of
this one list, which 0.2.92 told sessions not to save, and so only Haiku saved it. The case the variant
would help is therefore narrower than this plan assumed: a description that the hook reads as a
statement while the session reads it as a one-off. So far only "the first name is ..." is known to
fall there.

**Decision.** The variant stays frozen and unreleased. Experiment 166's row stays as counted; the
roadmap keeps the variant as a candidate for the day such a request is seen outside the harness.
