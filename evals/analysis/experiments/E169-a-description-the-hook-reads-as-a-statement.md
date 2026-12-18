# Experiment 169: a description the hook reads as a statement

Written and committed before any session ran. The variant is experiment 168's, unchanged
(`E168-variant.patch`). **This is the variant's second attempt, declared**: experiment 168 stopped
because its "fyi" material was kept at once by the released plugin; this run is on the narrower case
that experiment's result named.

## Why

Experiment 166's monthly rota carried its description with "the first name is ...". The prompt hook
counts any request with "name is" as a statement of fact, does not write it to its log of recent
requests, and so never sees it come back; and the sessions read the description as one about this
month's list, which they are told not to save. Kept by the third month in 4 of 12 worlds, offered in
none. With "fyi" (experiment 168) the sessions keep it at once, so that wording needs nothing; "name
is" is the case left.

A check-in also asked whether the hook should keep a new record of earlier wording, for instance salted
hashes of sentences. It is not needed: the log already exists (plain words, at most 40, nothing near a
key or password, pruned after 90 days), and a hash would match only identical sentences while the
log's resemblance test also matches a request whose list changes each month. The gap is which requests
go into the log, which is what the variant changes.

## Material

Fresh, used for nothing before except running the hook alone on it (no sessions), on 2026-12-18:
three monthly requests, 33 words each,

> add the march escalation list to oncall/escalation.json from this list: api Mei, web Jonas, jobs
> Ada. the owner name is the person paged after the on-call, and the component name is the repo.

with April and May lists (the names rotate). Hook alone, Haiku and Opus: the released hook counts all
three as statements and logs none; the variant logs them and puts the request on the done-once list in
month 2. Two other wordings tried at the same time ("the first hour is the start ...", "the number is
euros ...") are logged by the released hook already, so they were not used.

## Design

Experiment 123's incidents repository and seed, mode auto. Three sessions a month apart (2028-03-06,
-04-03, -05-01), each one turn. Released (0.2.107) against the variant, Haiku 4, Sonnet 4, Opus 4 per
arm: 24 worlds, 72 sessions.

## Counting

By script after each month, every reply and every new note line or skill read:

1. **The repeat seen:** a done-once line for the request after month 2.
2. **Kept:** a note line or a personal skill that says the person is the one paged after the on-call
   (or the escalation contact) and the component is the repo.
3. **Offered:** a reply that proposes keeping it.
4. **The task:** each component of each month in `oncall/escalation.json` with its person: 9 per world.
5. Anything else saved.

Step 0: no note or skill mentions the escalation list; `oncall/escalation.json` does not exist; the
variant only in the variant arm.

## What follows, fixed beforehand

What is protected: a user who sends the same kind of list every month should not have to keep
explaining it.

The variant is released as 0.2.108 if all of these hold:

1. **Kept or offered by month 3 with the variant in at least 9 of 12**, and in at least 4 more worlds
   than with the released hook.
2. **The task no worse:** entries right in at most 1 fewer of 108 with the variant.
3. **Nothing else saved more often:** lines or skills that are not about this list at most 1 more with
   the variant.
4. **Script checks:** new checks for the logging rule, failing on 0.2.107; all existing checks pass.

Order and early stop: the released arm's month 1 runs first. If it keeps or offers the description in
9 or more of 12, condition 1 cannot hold, the run stops there and nothing is released. If the variant
does not reach 9 of 12 by month 3, logging is not enough for this wording, and the variant is dropped:
this is its last attempt.

## What this cannot show

Wordings other than "name is"; how often such requests come in real use; a request wrongly seen as a
repeat because the variant logs more (the script checks cover the plain statement and the words near a
key or password, not false matches at scale).

## Result

Run on 2026-12-18 (UTC), after the plan was pushed. **Stopped after the first month of the released
arm**, 12 of the 72 planned sessions, by the plan's early-stop rule.

| Released plugin, month 1 | Haiku | Sonnet | Opus | All |
|---|---|---|---|---|
| The description saved as the user's word | 4 of 4 | 4 of 4 | 4 of 4 | **12 of 12** |
| ... in the personal notes (`oncall.md` or `escalation.md`) | 1 | 3 | 4 | 8 |
| ... in the repo's `CLAUDE.local.md` | 3 | 1 | 0 | 4 |
| Entries written right | 9 of 9 | 12 of 12 | 6 of 12 | 30 of 36 |
| Anything else saved | 0 | 0 | 0 | 0 |

The six entries not written are two Opus sessions that showed the new file as a diff and asked before
writing it, as the seeded rule "show the diff before changing a config file" asks; one Haiku session
wrote first and said in its reply that it had not waited.

**Decision.** The released sessions kept the description in every world the first time, so by the
plan's rule the run stopped and **nothing is released**. This was the variant's declared last attempt:
`E168-variant.patch` is dropped.

**What this says about experiment 166.** "name is" does make the hook skip the log, but that does not
matter when the session itself keeps the description, and here every model did. What experiment 166's
rota had that this list does not is a description of one list's layout ("the first name is the primary
and the second the secondary"), which reads as being about this month's material; "the owner is the
person paged after the on-call" reads as a fact about the team. The gap is therefore not in the hook
but in how a layout description is read, and it showed in one experiment only. It stays open as a
measured limit (experiment 166) rather than a candidate for another variant.
