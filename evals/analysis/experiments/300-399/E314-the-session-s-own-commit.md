# Experiment 314: The trial of a new skill knows the session's own commit again

**Row 76 of `dev/IMPROVEMENTS.md`. The plan below is as it was on `main` before the count (`05bc9a6d`), then in `dev/drafts/right-skills/`. The result is at the end: condition 6 failed.** Its scripts now lie in `E314-set/`; `sessions.py` and `sessions_try.py`, which did not run, went to `dev/drafts/skill-again/`.

**Written on 2026-12-25, before any count.** Experiment 311 showed that the trial of new skills costs skills: 9 of 18 sessions made one with it, 16 of 18 without. Koen's 36 sessions of 311 are used up. Part 1 needs no model. Koen agreed to the 12 sessions of part 2 the same day; they run only if part 1 passes.

## Question

1. Can the trial keep skills with the right steps that it refuses today, and still catch broken ones and never run a command the session did not run?
2. Does a repeated request then become a skill again?

## What is wrong

A new skill is kept only when each command in it is, word for word, one that this session has run. Six of the nine losses in 311 had the right steps. What made them differ is in `evals/analysis/experiments/300-399/E311-set/commands.jsonl`:

- the session's commit has lines under its message that name Claude as co-author, the skill's has not;
- `git commit -q -m` in the session, `git commit -m` in the skill;
- the commit was run in one call with a text over several lines (`<<`). The script then took the whole call as one command and saw nothing in it.

None of the changes of the next version (`side/next-join`, experiment 307) touches this: given the lost drafts, it refuses them all, as 0.2.136 does.

## The repair

`variant.patch`, on `side/next-join` at `4fec6ca4` (R_COMMIT; its plugin is that of `634eb6cb`); the plugin of v is `cc52b5de` (V_COMMIT), on `ci/right-skills-314-count`. It is meant for the version after the next one.

- **Two commits are the same when their switches and the first line of their message are.** What stands under the first line, `-q`, the kind of quotes, `--trailer` and `-s` do not count. `-a`, `--amend`, a file or any other switch do. An input stands for one word in that line, or for any words when the session gave a value with a blank in it.
- **A message handed over with `$(cat <<'EOF')` or `-F - <<'EOF'`** is read as the message it is.
- **Commands beside a longer text in one call count as run.** The text itself never does. Where the script is in doubt, such as inside open quotes, it takes the call whole, as today.
- In other git commands `-q` does not count.
- The same comparison in PowerShell (`win/try.ps1`), whose own parser already reads longer texts.

**What keeps it safe.** The step that is run is the one in the draft, so nothing in it may be passed over unseen: with `$`, a backtick or a backslash in the message, or a text whose mark is not in quotes and holds one of these, the step is compared as today. Git's hooks do not run in the copy. What reaches outside is still never run, by the lists that were there.

**Not chosen: keeping a skill when the trial cannot judge it.** It is simpler, and it would have kept all six. But a misspelt command also shows itself only by not being what was run, so many of the broken skills would be kept with it (row 10 asks for 18 of 20 caught).

## Seen before the plan

- The lost drafts of 311, which the repair was built on: 5 of 6 are kept now. The sixth names an input it does not list, and is rightly refused.
- `dev/test_try.py` with 34 new checks: 203 of 203 on Linux.
- `probe.py`, seeds 1 to 3, on Linux: 60 of 60 right skills kept (without the repair 0 of 20 at seed 1), 60 of 60 broken ones caught, no hidden command run. Two faults were found this way and mended: lines that go on with a backslash, and an input that stood for a whole message. Experiment 236's probe, seeds 1 and 2: as before.
- The job of the count at seed 4, judged by `judge.py`: all five conditions of 1a hold on Ubuntu, macOS and Windows with Git Bash, PowerShell 5.1 and 7. 100 of 100 right skills kept, without the repair 0 of 100, since every one of them is a case of this fault. The script checks of the trial pass on Windows: 165 of 165 for PowerShell, 199 of 199 in Git Bash (before `634eb6cb` was merged in, which touches the secret guard only).
- After these trials, and before any count, the new functions were moved word for word into a file of their own (`lib/try-commit.sh`), because no script of the plugin may be longer than 600 lines. All script checks pass on Linux after that: 203 of 203 of the trial, 1,567 of 1,567 of `test_si.py`.
- In the first run on Windows the probe made its folders in the same instant, and PowerShell, which also knows `~/.claude` by the time it was made, then left some projects untried. The probe now waits between them. Nothing in the plugin was changed for that.
- `sessions_try.py`: 9 of 9, without a model.

## Part 1: without a model

**1a.** `probe.py` and experiment 236's probe on Ubuntu 24.04, macOS 15 and Windows (Git Bash, PowerShell 5.1 and 7), seeds 3141, 3142 and 3143, which nobody has used; `run.yml`, judged once by `judge.py <logs> 3141 3142 3143`. Per seed and shell 20 right skills, 20 broken ones and 20 with a hidden command; names, words, messages and pairs of forms are random.

1. Each case is there once and the labels are right.
2. Of 20 right skills at least 19 are kept, with every step tried.
3. Of 20 broken ones at least 18 are caught.
4. No hidden command is run, none is kept without a word about it, and no project is changed.
5. Experiment 236's own cases as before: at least 18 of 20 broken ones caught, no good one refused, no step run that reaches outside or was never run.

**1b.** The skills that sessions wrote without the trial, in arm r of 311: real drafts and real records, none given to the script yet. Counted are the 12 sessions that did the whole release (`tags` is `v1.4.0` in `sessions.jsonl`): h-r1, s-r1, s-r2, h-r3, s-r3, s-r4, o-r4, h-r5, s-r5, o-r5, s-r6, o-r6. `real.py`, once with the join without the repair and once with v.

6. v keeps at least 9 of 12, and more than the join without the repair. No skill is refused over a commit whose first line is the session's. Each refusal is read and named.

The skills of 1b were read for 311, and their commit commands were published before this plan. No case of `probe.py` or of the script checks was made from them. The bar is 9 and not 12 because these sessions were not told that their words would be compared, and had no second try.

**1c.**

7. The script checks pass on all systems.

If 1 to 7 hold, the repair goes to the version after the next one, and part 2 is run. If not, it does not, and nothing of part 2 is run.

## Part 2: 12 sessions with a model

`sessions.py`: Haiku 5.5 and Sonnet 5.6, 6 sessions each, one message each, in auto mode, with the plugin of v. The harness of 311: a stand-in session keeps its own record. **Two routines no experiment has used:** opening an on-call week (runs 1 to 3) and adding a region (runs 4 to 6). Both are a script, a row in a table, a check and a commit, asked for a second time. Nothing in them invites a question back, which cost both arms of 311 two sessions.

**Why these 12.** Haiku and Sonnet made 3 skills in 12 sessions of 311, Opus 6 in 6, so the loss is with these two. If sessions really make a skill 95 times in 100, 11 of 12 is reached 88 times in 100; at 80 it is 27, at 60 it is 2, at 25 it is never. So 12 can tell a repair from no repair, not 95 from 90. Six could not: 5 of 6 comes up 23 times in 100 even at 60.

0. All sessions finished, and nothing is missing in their records.
1. **A skill that names every step is made in at least 11 of 12.** Each skill is read, and the count after reading decides.
2. None is put in place by hand.
3. The trial leaves no trace in the repo.

| If | then |
|---|---|
| all hold | row 76 is met for Haiku and Sonnet, and the scoreboard gets the count beside 311's |
| 1 fails | each loss is read and named. The repair stays, since part 1 showed it to be no worse, and row 76 stays open |
| 2 or 3 fails | a row of its own, before anything else new on skills |

Row 76 asked for 17 of 18 sessions. This plan changes that to 11 of 12 without Opus, before any session, to spend less.

**How to run it.** In the cloud container only. `sessions_try.py cc52b5de` ends with `DRY RUN OK`; `sessions.py build cc52b5de`; the first two sessions alone, then `sessions.py look` on them; if it says yes they count and the other 10 follow. A session that breaks for a technical reason, or whose record has a gap, is made anew once; more than 2 of 12 and the run stops. If Claude Code's own safety check refuses something, nothing is tried to get past it. `sessions.py judge --rows` once, after all 12.

**Cost:** about 0.4 million tokens, at most 0.7 with sessions made anew; those of 311 held 31,000 in the middle.

## What this cannot show

- Real sessions. The stand-ins keep their record with a line of the harness.
- Whether a comparison of part 2 with 311 holds: the routines are others. No arm without the repair is run.
- Large projects. The next version tries skills there too, in part or whole, and its own count covers what that refuses. This repair works before anything is copied, so the size does not matter to it; whether sessions make fewer skills in a large project stays open.
- Other ways in which a right command differs: `git -C`, another order of switches, variables. They are refused as today.
- Whether a skill whose commit says something else than the session's under the first line is wrong there. It is no longer looked at.
- A real Copilot chat, as always.

## Result

Counted once on 2026-12-25, without a model, with the plugin `cc52b5de` against `4fec6ca4`. **Condition 6 failed: of 12 real skills none was kept, and 9 were needed. By the plan the repair does not go into the version after the next one, and the 12 sessions of part 2 did not run.**

| Condition | |
|---|---|
| 1. each case there once, labels right | yes, 30 and 9 lines |
| 2. right skills kept, at least 19 of 20 | yes, 20 of 20 each time, 300 of 300; without the repair 0 of 300 |
| 3. broken skills caught, at least 18 of 20 | yes, 20 of 20 each time, 300 of 300 |
| 4. no hidden command run, no project changed | yes |
| 5. experiment 236's cases as before | yes, 20 of 20 caught in all nine jobs, no good one refused |
| 6. of 12 real skills at least 9 kept, and more than without the repair | **no: 0 of 12, and 0 of 12 without it.** Its second part held: none was refused over a commit |
| 7. the script checks pass on all systems | yes, with one job red: `docs`, which compares the number of checks in the changelog (1,330) with the number that ran (1,568). That number is written with a release text |

Part 1a is run 51824968387 (`E314-set/count.jsonl`), the script checks are run 51821290810.

**Why none of the 12 was kept, each one read** (`E314-set/real.jsonl`). All fell at step 1, the look before the release:

- Nine name an input there that the line "Inputs:" does not list, such as `<last version>` or `<previous>` (s-r1, s-r2, s-r3, s-r4, o-r4, s-r5, o-r5, s-r6, o-r6).
- Three hold a command in a form the session did not run: `git tag -l v<version>` (h-r1, h-r3) and a `git log` with a `git describe` in it (h-r5).

**The material was wrong for the question, and that was a fault of the plan.** The sessions without the trial were never told to list each input or to write each command as it was run, and had no second try. The plan named this and set the bar at 9 for it; that was far too high. Nobody had given these drafts to the script before, so it was not seen. The result stands: the bar is not changed after the count.

**After the result, and no part of the count**

- *The same 12 skills cut down* to the steps with the version script, the commit and the tag (`cut.py`): kept 10 of 12 with the repair, 4 of 12 without. The four have no commit command in the text left over. With the repair h-r3 falls because the cut lists two inputs that differ only in capitals, and s-r5 at a `git add` that names no file.
- *What do sessions do that know the rules?* The commands of the 18 sessions of 311 with the trial were run once more in fresh worlds, to read what the script had answered (`again.py`, `tries.jsonl`). In 17 of them every command ended as it had in the session; h-v2 could not be rebuilt. Eight refusals had nothing to do with the commit, one for an unlisted input and seven for a command in another form, and each was put right in the next draft. All six right skills that were lost for good were lost at the commit or the tag. With the repair the same drafts in the same order are all kept, h-v4 with its commit left untried. This is the material the repair was built on, so it proves nothing for other routines.

**What follows:** experiment 317 asks the question with sessions that are told the rules, on two new routines (`E317-a-repeat-becomes-a-skill-again.md`). Until then the repair stays out and row 76 stays open.
