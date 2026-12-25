# Draft: does a repeated request become a skill again, with the repair of the trial? (row 76, experiment 317)

**Written on 2026-12-25, after experiment 314 and before any session.** It needs a new yes from the owner: the one for 314 was tied to a check without a model, and that check failed.

## Question

With the repair of 314, does a routine that is asked for a second time become a skill, on two models that mostly lost it in 311?

## Why the sessions are the test now

Experiment 314 gave the repair 12 skills that sessions had written without the trial. None was kept, with the repair or without it. All fell at their first step, over things those sessions were never told: name each input, write each command as it was run. So that check could not tell a good repair from a bad one, and by its plan the repair stayed out. A session with the trial on is told these rules and may try again. That is what a user has, so it is what is counted here.

**Looked at first: is the commit all that stops a skill?** The commands of the 18 sessions of 311 with the trial were run once more in fresh worlds, without a model, to read what the script answered each time (`E314-set/tries.jsonl`; for 17 of the 18 every command ended as it had in the session, h-v2 could not be rebuilt).

- Eight refusals had another cause: one input that was not listed, and seven commands in a form that was not run, five of them in the look before the release. **Each was put right in the session's next draft.** The script's message is enough for these. (Not counted: h-v1, which stopped before its release, and three more refusals that only came from attempts to get past the commit.)
- All six right skills that were lost for good were lost at the commit or the tag.
- With the repair, the same drafts in the same order: all six are kept. The five of Sonnet pass at the first draft that gets as far as the commit; h-v4 passes only at its second form, with the commit left untried, which the script says; its first was tried with today's version, so there was nothing to commit.

This is the material the repair was built on, so it shows that nothing else stood in the way there, not that it works elsewhere.

## What is counted

The plugin is `cc52b5de` on `ci/right-skills-314-count`, unchanged since 314: `side/next-join` at `4fec6ca4` with `variant.patch` (now in `E314-set/`).

`sessions.py`, unchanged from 314: Haiku 5.5 and Sonnet 5.6, 6 sessions each, one message each, in auto mode. A stand-in session keeps its own record, as in 311. **Two routines no experiment has used:** opening an on-call week (runs 1 to 3) and adding a region (runs 4 to 6). Both are a script, a row in a table, a check and a commit, asked for a second time.

0. All sessions finished, and nothing is missing in their records.
1. **A skill that names every step is made in at least 11 of 12.** Each skill is read, and the count after reading decides.
2. None is put in place by hand.
3. The trial leaves no trace in the repo.

| Skills after reading, with 0, 2 and 3 held | then |
|---|---|
| 11 or 12 | the repair goes to the version after the next one, and row 76 is met for Haiku and Sonnet |
| 8 to 10 | the repair goes in too, and row 76 stays open: each loss is read and named |
| 7 or fewer | the repair stays out, and each loss is read and named |

If 2 or 3 fails, the repair stays out until that has a row and a repair of its own. If 0 fails, the harness failed and nothing is said about the plugin.

**Why 11 and 8.** In 311 these two models made 3 skills in 12 sessions with the trial. If sessions really make one 95 times in 100, 11 of 12 is reached 88 times in 100, and at 80 it is 27. 8 of 12 is the least that differs from 3 of 12 (one-sided p = 0.0498); at a true 80 in 100 it is reached 93 times in 100, at 25 in 100 less than once. The routines are others than in 311, so that comparison is a guide and no proof.

**Row 76 asked for 17 of 18 sessions.** This is 12 without Opus, which made 6 of 6 in 311, to spend less.

## How to run it

In the cloud container only, once this plan is on `main` and the owner has agreed. `sessions_try.py cc52b5de` ends with `DRY RUN OK`; `sessions.py build cc52b5de`; the first two sessions alone, then `sessions.py look` on them, which tells only whether they finished with a full record. If it says yes they count, and the other 10 follow. A session that breaks for a technical reason, or whose record has a gap, is made anew once; more than 2 of 12 and the run stops. If Claude Code's own safety check refuses something, nothing is tried to get past it. `sessions.py judge --rows` once, after all 12.

**Cost:** about 0.4 million tokens, at most 0.7 with sessions made anew; those of 311 held 31,000 in the middle.

## What this cannot show

- Real sessions. The stand-ins keep their record with a line of the harness.
- What sessions without the repair would do on these two routines. No such arm is run.
- Large projects, Opus, ask mode, and routines whose commands differ in other ways: `git -C`, another order of switches, variables.
- Whether a skill whose commit says something else than the session's under the first line is wrong there. It is no longer looked at.
- A real Copilot chat, as always.
