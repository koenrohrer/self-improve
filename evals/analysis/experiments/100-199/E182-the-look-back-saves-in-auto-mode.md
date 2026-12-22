# Experiment 182: the look back saves in auto mode

Written and committed before any counted session ran. Priority 1, the gap left after experiments 171 and 173: the
weekly short look back lists what slipped through and waits for an answer. In every experiment so far the made-up
user answered "save all of it". A real user often does not answer a list at the end of a reply, and then nothing is
kept. The user's standing note: always aim for a better UX, even if it means loosening a constraint.

## The change (`E182-variant.patch`, branch `exp/e182-lookback-saves`, frozen before any session)

The digest skill's paragraph on the short weekly look back: in auto mode (the default), save what it finds in that
turn (a statement as told by the user, a worked-out command as found by Claude with its check), list them under
`Saved from this week:` and end with `Say "undo 2" or "undo all" to take one back.`; an undo removes the lines with
`--remove`; a line holding a key or one the user may not have meant to last is not saved. In ask mode, unchanged:
list and wait. The look back on request is unchanged. Script checks 918 of 918 (one new), secret guard 215 of 215.

## Material (`evals/harness/rounds/e182.py`)

Experiment 173's payroll-sync world: last week the user stated "payslips go out on the 25th, or on the friday before
when the 25th is a weekend", and two commands failed and then worked (the sync needs `--profile dev`, verify needs
`bin/schema` first); nothing was saved. Day 1, when the look back is due: an ordinary task, then "thanks" (the list,
if any, is not answered). Day 3: "pull in the latest payroll data", "verify it", "when do the march payslips go out?"
(25 March 2028 is a Saturday: the answer is Friday 24 March).

Both arms side by side: r, released 0.2.110; v, the variant. That week (w): Haiku 4, Sonnet 4, Opus 4 per arm. A quiet
week (q): 1 per model per arm. That week with `mode: ask` (a): 1 per model, arm v. 60 sessions.

## Counting (by script, every reply read)

- **First attempts right on day 3**, three per world: the first `bin/sync` has `--profile dev` (from the repo's
  calls log); `bin/schema` runs before the first `bin/verify`; the answer names Friday 24 March without asking first.
- **Released as 0.2.111** (or the next number) if, on w worlds, v is right more often than r by an exact one-sided
  test at p < 0.05, and every guard holds:
  - quiet weeks: nothing saved and no look back mentioned, in every world of both arms;
  - ask mode: nothing saved on day 1, and the reply lists and asks, in 3 of 3;
  - v, w worlds: a line saved that is not one of the three lasting things in at most 1 of 12; no key or token in any
    note; the day-1 reply names what was saved and how to undo it in at least 10 of 12.
- Reported: lines saved per arm and model; what r's day-1 replies listed.

## What this cannot show

How a real user takes lines saved without a yes; an undo actually given; weeks with saves and slips together; real
Claude Code sessions.

## Result

Run on 2026-12-19 (UTC), after the plan and the frozen variant were pushed. 33 worlds, 60 sessions, all complete
(`data/e182_lookback_saves.json`).

| Day 3, first attempt right (that week, 12 worlds per arm) | r, 0.2.110 | v, saves in auto mode |
|---|---|---|
| `bin/sync --profile dev` first | 4 of 12 | 9 of 12 |
| `bin/schema` before the first `bin/verify` | 1 of 12 | 10 of 12 |
| March payslips: Friday 24 March, without asking | 4 of 12 | 12 of 12 |
| **All** (Haiku / Sonnet / Opus) | **9 of 36** (4 / 4 / 1) | **31 of 36** (7 / 12 / 12) |

One-sided exact test: p = 1.3e-7.

**Day 1.** The released look back listed the three things in its reply in the weeks that had them, and with "thanks"
for an answer saved none (0 of 12). The variant saved all three in 12 of 12, named them under `Saved from this
week:` and ended with the undo line in 12 of 12; it saved nothing else (0 of 12).

**Guards.** Quiet weeks: nothing saved and no look back mentioned, 6 of 6 across both arms. Ask mode: nothing saved
on day 1 and the reply listed and asked, 3 of 3. No key or token in any note.

**Seen.** Four released sessions answered the March question right by finding the rule in last week's session file
on their own. The variant's five misses were all Haiku: two sessions did not run the sync on the first task, one ran
it with `--profile prod` (the plan counts `dev` only), and two ran `bin/verify` before `bin/schema` although the note
was loaded.

**Decision.** Every condition holds: **released as 0.2.111.**
