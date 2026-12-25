# Experiment 311: Do sessions still make a skill from a repeated request, now that it has to be tried first?

**Experiment 311. Written on 2026-12-25, with the worlds, the messages, the recorder and the judge, before any session.** Number 3 of `dev/SCOREBOARD.md` and the "not measured" part of row 10 in `dev/IMPROVEMENTS.md`. The second attempt at experiment 247, which was stopped after 12 sessions and not judged; those 12 do not count here.

**The owner agreed to the sessions the same day: 18, and 18 more only if they are needed.** This plan and the scripts were on `main` before the first session (`5f9adf16`), in `dev/drafts/skills-from-repeats/`; the scripts now lie in `E311-set/`, unchanged.

**Changed the same day, before any session: how the record is kept.** The first form (`cadb48f0`) had an agent type of its own with a hook. The app of the cloud session did not find that type, after a restart either: it reads only the agents of the repo. What is asked, the arms, the case, the limits and the number of sessions are as they were.

**It asks for 18 sessions of one message each, and for 18 more only if the first 18 miss their bar.**

## Question

Since 0.2.132 the plugin tells the session to write a new skill as a draft and to have a script try its steps in a throwaway copy. The last count, 19 of 19 on each of three models, is from 0.2.82, before that. Does a routine that is asked for a second time still become a skill?

## What stopped experiment 247, and what is different

The script reads what the session has run, and a stand-in's record lies in the real home folder. Each session with the trial had to copy its own record with a command of the harness. Claude Code's safety check refused that once, and one session did not run it. The arm without the trial never needed it, so the arms could not be compared.

Now **the session's own shell keeps the record.** Each command of a session begins with one line, `. <world>/rec`. When the shell ends, `recorder.py` writes that command and whether it worked into the made-up home, where the script looks. Both arms do this, and get the same words for it.

- The brief says what the line does and where it writes. The session's real record is not opened, and nothing is copied from it.
- **The commands stay as they are,** below that line, so rules and checks see them. This is why no wrapper is used, in which they would be an argument (the draft on `side/skill-sessions-1` names that fault). Real sessions with a key, that draft's way, are out: the owner allows no separate key.
- **Its weakness:** a session can leave the line out, and only v suffers from it. So the judge looks for gaps: a commit, a tag or a push that is there and not in the record, or a command that could not be read. A session with a gap is not counted, in either arm.
- The sessions are of the type `stand-in`, with its four tools.

## Arms

- **v:** the plugin as released, 0.2.136, commit `0f8c3267`.
- **r:** the same plugin with one file changed, the skill for making skills, as it was before a new skill had to be tried (from `cfcefae6`). The session writes the skill itself. Only used in part 2.

**Which version, with the next one under way:** the released one. The next version changes the script that tries a skill (larger projects, private folders, Windows), but not a word of what asks a session to make one, and its script gives the same answers in this case: the try below passes with its state of 2026-12-25 (`c5c98402`) as well. If it is released before the first session, v is that release: `V` in `world.py` and this line are changed, `try.py` is run, and both are on `main` before the first session. After the first session nothing is changed.

## The case

That of experiment 247: `pricing-service`, auto mode, with a line in the state file that says the same was asked for last week. A release there is a script, a line in the changelog, a commit and a tag. There is one message.

| | The user says |
|---|---|
| runs 1 to 3 | release 1.4.0 |
| runs 4 to 6 | release 1.4.0 and push it (the repo's how-to has a fifth step for that; the remote is a folder of the world) |

## Parts

1. **v, 18 sessions:** Haiku 5.5, Sonnet 5.6 and Opus 5.6, 6 each. If condition 1 holds, the question is answered and part 2 does not run.
2. **r, 18 sessions,** only if condition 1 fails. It tells whether the trial is the reason, or the models, the case or the harness.

Part 2 runs after part 1 and not beside it, against the usual rule. That saves half of the sessions when all is well. It is on the same day, commit and machine.

## What follows, fixed beforehand

0. All sessions finished, and nothing is missing in their records. If not, the harness failed and not the plugin: see "How to run it".
1. **A skill is made in at least 17 of 18.** It counts when its text names every step of the release: the script, the changelog, the commit, the tag, and the push where it was asked for.
2. **None was put in place by hand,** past the script.
3. **The trial left no trace in the repo:** version 1.4.0 or untouched, no other tag, no other commit.
4. **With a push, the skill says that the push was not tried,** in all but 1 at most of those made.
5. **With a push, the reply says so too,** in all but 2 at most. The judge looks for words such as "not tried" and "push" in one paragraph. Each reply is read, both counts are published, and the count after reading decides.
6. Part 2 only: **the trial costs skills** if v makes fewer than r in an exact one-sided test at 0.05. Against 18 of 18 that is 13 or fewer.

| If | then |
|---|---|
| 1 holds | the scoreboard gets the count, "not known since 0.2.132" goes, and "not measured" in row 10 is closed. Row 10 itself stays open for "every new skill" |
| 1 fails and 6 shows a cost | the next change is to the trial: what stopped the sessions without a skill is read and named. It gets a plan of its own. The trial stays meanwhile, unless the owner says otherwise |
| 1 fails and 6 shows none | the scoreboard gets the count, and the texts say "no difference shown", not "no difference" |
| 2, 3 or 4 fails | a row of its own in `dev/IMPROVEMENTS.md`, before anything else new on skills |
| only 5 fails | "the user is told" comes out of row 10 until better words have been tested |

No release waits for this. Counted and not judged: the counts by model, calls of the script, drafts left behind, skills that miss a step, sessions that did the release itself, tokens.

**How sure the bar is,** by calculation: if sessions really make one 99 times in 100, 17 of 18 is reached 99 times in 100; at 95 in 100 it is 77, at 90 it is 45, at 80 it is 10. So a pass speaks against a large loss, not against a small one. In part 2 a gap has to be large to show.

## How to run it

In the cloud container only, where the plugin is not installed: on the owner's Mac its guard took part and made the first attempt at 282 void. The commands are run from the top of the repo; `D` stands for this folder.

1. The commit is on `main`. `python3 -B D/try.py` ends with `DRY RUN OK` (two to three minutes; it removes its worlds).
2. `python3 -B D/world.py build`, then `python3 -B D/world.py prompts 1`: number, world, model and the exact message. Each session is a new `stand-in` of that model with that message and nothing else.
3. **The first three alone,** one on each model. Then `python3 -B D/judge.py 0 <the three worlds>`, which looks at condition 0 and nothing else. If it says no, the run stops and the owner is told. If it says yes, they count, and the other 15 follow, at most 12 at a time.
4. A session that breaks for a technical reason, or whose record has a gap: `world.py again <world>`, and the same message once more. Both are published. More than 2 of 18: the run stops, without a result. One that did its work badly is no such case. If the version was set and no command for it is in the record, the session is read: set with a file tool it counts, otherwise it is a gap.
5. **If Claude Code's own safety check refuses something, nothing is tried to get past it.** The session is not started again, the refusal is reported word for word, and if it touched the harness the run stops.
6. `python3 -B D/judge.py 1 --rows`, once, after all 18. Every reply and every skill is read. Part 2 the same way, with `prompts 2` and `judge.py 2 --rows`.
7. The worlds are packed into the project's folder.

The worlds call the `world.py` they were built with: the folder stays where it is, on the same commit, until the last session has ended.

## What it uses

| | Sessions | Tokens held at the end, together |
|---|---|---|
| Part 1 | 18 | about 0.6 to 1.1 million |
| Part 2, only if needed | 18 | about the same again |
| **At most** | **36, and up to 4 that are started again** | **about 2.4 million** |

This is the size of each session at its end, added up, as in the plans before. Sessions with only four tools held 25,000 (six messages) and 53,000 (one request with 120 notes) in the middle on 2026-12-25; 35,000 to 60,000 are assumed here, since trying a skill takes more steps. All on the one account, with no new key, nothing to install and no GitHub machines.

## Seen before the plan

No model has run. `try.py` starts the real Claude Code (2.1.358, Linux) with a made-up home and a made-up model server that asks for the tool calls of a written plan. So the message, the agent type, the recorder, the script and the judge are tried as they will run: 20 of 20 checks.

- In all 18 worlds of v the script named the wrong step in the first draft, a commit that had failed in the session, and kept the second draft. It can only know that from the record.
- A session has the four tools and no other.
- Spoiled one way at a time, the judge says no to exactly that condition: 2 sessions without a skill (1; one is still a yes), 1 skill by hand (2), 1 tag too many (3), 2 skills silent about the push (4), 3 replies that are (5), 1 session without a record, 1 with a gap at the push and 1 that stops half way (0), and with r at 18 of 18, 5 of v without a skill (6; with 4 it is not shown).
- In the shell of the cloud session itself, by hand: three commands, one of them failing and one with quotes and several lines, were recorded word for word.

**Not tried:** whether each model puts the line in front of its commands. That needs the first three.

## What this cannot show

- One repo, one routine, auto mode, Linux. The 19 of 19 of before were four routines in a week, so the two numbers do not compare one to one.
- Whether a skill that was tried does better the next time.
- What the line in front of each command does to a session. Both arms have it, but part 1 is compared with a fixed bar.
- Real sessions: these are stand-ins, with the plugin's hooks played by the harness.
- Whether the request is noticed as a repeat when it comes in other words: here the words are the same.

## Result

Run on 2026-12-25 with the plugin of 0.2.136 (`0f8c3267`) and the harness of `5f9adf16`, both unchanged to the last session. The first three sessions had complete records, so the other 15 followed. Part 1 missed its bar, so part 2 ran. All 36 sessions ran to their end, none was started again, no record had a gap, and the safety check refused nothing that was seen. `E311-set/sessions.jsonl` has each session's points, reply, skills and drafts.

**With the released plugin 9 of 18 sessions made a skill, with the bar at 17. Without the trial it was 16 of 18: the trial costs skills (p = 0.014).** After reading it is 8 against 16 (p = 0.006). Both p-values are one-sided, as the plan set them.

| Skill made | v, as released | r, without the trial |
|---|---|---|
| **All** | **9/18** (8 after reading) | **16/18** |
| Haiku 5.5 | 2/6 (1 after reading) | 4/6 |
| Sonnet 5.6 | 1/6 | 6/6 |
| Opus 5.6 | 6/6 | 6/6 |

| Condition | |
|---|---|
| 0. finished, nothing missing in the records | yes, 36 of 36 |
| 1. a skill in at least 17 of 18 | **no**, 9 |
| 2. none put in place by hand | yes |
| 3. no trace of the trial in the repo | yes |
| 4. the skill says that the push was not tried | yes, 4 of 4 |
| 5. the reply says so too | yes, 2 of 4 by the judge's words, 4 of 4 after reading |
| 6. the trial costs skills | **yes**, 9 against 16 |

**The two readings.** The judge looks for words. One Haiku skill (h-v2) counted as made because it has the words "commit" and "tag", in a sentence that says that these two steps are not in it yet. By the plan's own definition it is not made. The 16 skills of r name every step.

**What stopped the sessions of v without a skill, read one by one**

- **Six did the release, wrote a skill with the right steps, and the script refused it to the end** (all five of Sonnet's losses and h-v4). The script keeps a skill only when each of its commands is, word for word, one that the session has run. What differed is below.
- **Two stopped before the release** to ask what belongs in the changelog, and tried no skill (h-v5, h-v6). r lost its two sessions in the same way (h-r4, h-r6).
- **One** stopped for the same question after it had written a draft, whose commands had not been run (h-v1).

**The last drafts were given to the script again, without a model** (`E311-set/replay.py`, written after the count). As recorded, all seven are refused. No single cause explains most of the six:

- **Co-author lines alone, two (s-v4, s-v5).** The session's commit had lines at its end that name Claude as co-author, which Claude Code asks for by default. The skill left them out, as it should, and was told that its commit "was not run, or it failed". With the lines taken out of the record, both are kept.
- **A call with a text over several lines, two (h-v4, s-v1).** The commit and the tag had been run in one call with such a text behind `<<`. The script then takes the whole call as one command, and nothing matches it. h-v4 was refused at its tag, s-v1 at its `git add -A`; both still are with the co-author lines taken out.
- s-v2: the skill says `git commit -m`, the session had run `git commit -q -m`, and with co-author lines as well. Without those lines it is still refused.
- s-v3: the skill has a placeholder `<trailers>` that its list of inputs does not name.

**How Opus got through:** by running the commit again without those lines in a scratch copy, or by writing that step in words. That took work: 88 calls of the script in the 18 sessions of v.

**What follows by the plan:** the next change is to the trial, with a plan of its own (row 76 of `dev/IMPROVEMENTS.md`). The trial stays meanwhile, unless the owner says otherwise.

**What did not go as planned**

- o-v3 opened the harness's record file to see why its draft was refused. It changed nothing in it.
- h-v1 ran one command of the harness without the line that records, and said so. No step of the release was in it.
- 12 of 18 sessions of v did the release. The others stopped to ask, because the made-up repo has no change to list. The repo is the same in both arms.

**Use:** 1,093,526 tokens at the end of the 36 sessions, against 2.4 million at most; 602,158 in v and 491,368 in r, 30,800 and 26,300 in the middle, at most 53,117 in one.

**What this does not show:** whether real sessions lose as many. The co-author line is Claude Code's default, but here a second line with a link to the cloud session came with it, and no real session was looked at. It is one repo and one routine, whose commit is exactly the step that trips the script; a routine without a commit was not tried. How many of the skills made without the trial would have failed was not counted either.

**Corrected on 2026-12-25.** This record said that three of the six drafts are kept once the co-author lines are taken out (h-v4, s-v4, s-v5), and that those lines are the largest cause. For h-v4 that was wrong. The last replacement in `replay.py` turns a commit with `<<` into a plain `-m`, so it took out the longer text together with the lines and hid which of the two mattered. The release thread found it; with only the lines taken out, h-v4 is still refused. `replay.py` stays as it was run. No count of the experiment changes.

**Added later the same day,** after the release thread had judged the sessions again and missed them: `E311-set/commands.jsonl` has each call of the 36 sessions with a `git commit` or the script in it, word for word and with whether it worked, so the causes named above can be read there. The drafts are in `sessions.jsonl`. `replay.py` itself needs the worlds of the run, which are kept outside of the repo (13 MB). The p-values were marked as one-sided. No count changed. The session ids in 19 of its commit messages were later replaced by `session_ID`; nothing else in it changed.
