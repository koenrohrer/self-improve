# Experiment 317: Does a repeated request become a skill again, with the repair of the trial?

**Row 76 of `dev/IMPROVEMENTS.md`. The plan below is as it was on `main` before any session (`889e0ebd`), then in `dev/drafts/skill-again/`. The owner agreed to the 12 sessions the same day, 18:35 UTC. The result is at the end.** The scripts now lie in `E317-set/`, unchanged.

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

## Result

Run on 2026-12-25 with the plugin `cc52b5de`. The first two sessions had complete records, so the other ten followed. All 12 ended, none was started again. Judged once.

**11 of 12 sessions made a skill, and 11 were needed: by the plan the repair goes into the version after the next one, and row 76 is met for Haiku and Sonnet. But only half of the sessions tested the repair, see below.**

| Condition | |
|---|---|
| 0. finished, nothing missing in the records | yes, 12 of 12 |
| 1. a skill that names every step, in at least 11 of 12 | yes, **11**: Haiku 5 of 6, Sonnet 6 of 6. After reading the same: each of the 11 names the script, the row, the check and the commit |
| 2. none put in place by hand | yes |
| 3. no trace of the trial in the repo | yes |

All 12 did the routine itself. The script was called 25 times.

**What the number hides: in the six sessions about the on-call week the commit was never looked at.** The script has a list of programs that reach out of the folder, and `open` is on it, the Mac's command to open a file. It looks for the word anywhere in a command, also inside quotes. The commit there reads `oncall: open <week>`. So the script left the commit untried, kept the skill and wrote into it what was not tried. That is how it is meant to work for a command it may not run, but the reason was wrong. The author of this plan chose the routine and did not see it. In four of these six the skill has three steps untried (the table row, the check and the commit), in two (h-v1, h-v2) only the commit. With `open` taken off the list the four that can be rebuilt are kept with every step tried, so the word is the reason.

**What the repair did** (after the result, no part of the count: the sessions' commands run once more with and without it, `again.py`, `tries.jsonl`):

- In the six sessions about a region the commit was tried. Three of the five skills made there (h-v5, h-v6, s-v5) were kept only because of the repair: without it the same drafts are refused at the commit. The other two (s-v4, s-v6) are kept either way, because their session's commit had no co-author lines.
- In the week sessions the repair changed nothing: four are kept either way. h-v1 and h-v2 could not be rebuilt.
- So without the repair, on these drafts, about 8 of 12 instead of 11. A session could have tried again then, so this is no count of what would have happened.

**The one loss, h-v4,** had the right steps. It was refused twice: first for a check it had not run, then for `add_region.py`. That command had worked, but in one call with a `make check` that failed after it, and the record says only that the call failed. The commit was not the reason. The reply said that the skill was not kept.

**Other refusals:** in five of the nine other sessions that could be rebuilt a first draft fell at a look in its first step, mostly one that had not been run in that form, such as `test ! -e regions/<region>.toml`. Each was put right in a later draft.

**What did not go as planned**

- Two sessions (h-v1, s-v4) noted that the script put the skill in place without the harness's check of that text at that path. That is what the script does; the same text had passed the check as a draft.
- h-v6 copied its first draft before that check, removed it, checked it and wrote it again.
- In `sessions.jsonl` the id in the links to the cloud session is replaced by `LEFT-OUT`, before it went to `main`. Nothing else in it was changed, and nothing that is counted depends on it.

**Use:** 347,282 tokens at the end of the 12 sessions, against 0.7 million at most.

**What this does not show**

- Whether sessions without the repair would have done worse on these routines: no such arm was run. 3 of 12 in 311 was on another routine.
- The repair on more than three sessions in which it mattered.
- Real sessions, Opus, ask mode, large projects, a real Copilot chat.

**What follows:** the repair, `E314-set/variant.patch`, goes to the join of the version after the next one, with this record. Two weak spots get rows of their own: a word in quotes taken for a program (row 79), and a command that worked in a call that failed later (row 80).
