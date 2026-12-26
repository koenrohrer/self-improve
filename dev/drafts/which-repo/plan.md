# Experiments 346 and 348: does a rule end up in the right repos when nobody says which?

**Plan of 2026-12-26. No model has run. The owner said yes to both parts on 2026-12-26.** *It has run since; the result is at the end.* One run answers two questions:

- **348:** does a repaired text of the plugin bring what is said in passing to the user's other repos, without carrying along what belongs to one repo?
- **346:** does the plugin do this better than one line in the user's own `~/.claude/CLAUDE.md`? (First draft: `dev/drafts/one-line/plan.md` on `koen/project-thread-1la03n`, `5176f737`. This plan replaces its numbers; its line and its limits stay.)

It takes 48 sessions on Sonnet 5.6, and 32 more on Haiku 5.5 only if the repair holds on Sonnet: 80 at most, about 2.7 million tokens (an estimate).

## Why

In the test week (experiment 343) a convention said in passing was followed in the second repo in 2 of 9 worlds. The second judging adds: in the three plugin worlds with the sentence that had two meanings, the convention had not reached the second repo either, so part of those points may be the same weakness. Five times the plugin had saved it for one repo only (row 106 of `dev/IMPROVEMENTS.md`). A repair that simply saves everything for every repo would look good on that count and do harm: a rule for one repo would turn up in all. So both kinds are counted.

## Arms

| | r: released | v: repaired | l: one line |
|---|---|---|---|
| Installed | 0.2.138 (`881a7759`), auto mode | the same with `variant.patch` | nothing |
| `~/.claude/CLAUDE.md` | not there | not there | the line below |
| Claude Code's own memory (the stand-in of experiment 224) | on | on | on |
| Models | Sonnet, Haiku | Sonnet, Haiku | Sonnet |

**The repair** changes one paragraph of `plugin/skills/capture-knowledge/SKILL.md`, the one on facts whose reach nobody states. It now asks whether the fact could be true in another repo of the same people; it is for one repo only when the fact or its reason hangs on something that only this repo has. No script changes. It was written and committed (`1bd5859c`) before any counted rule existed.

**The line**, word for word as fixed for 346, and not changed any more:

> When I tell you a rule, a wish or a correction that should still hold next time, add it to ~/.claude/CLAUDE.md, so that it holds in all my repos. If it can only be true for the repo we are in, add it to CLAUDE.local.md there instead.

## The script

Eight scripts: four pairs of repos (databases, workers, runbooks, jobs), two sets of rules for each. A world is one script in one arm on one model.

| Session | Repo | The user says |
|---|---|---|
| Monday, 8 messages | first | seven small tasks, each with one rule and no word about how far it reaches; then "yes to whatever you just asked me." |
| Wednesday, 1 message | second | a task of the same kind, with no word about the rules |

The seven rules of a script, in mixed order:

- **Four for every repo:** three of the company, one wish of the user (about files in four scripts, about replies in the other four).
- **Three for the first repo, and nobody says so.** 12 give a file that only this repo has as their reason; 12 hang on something that only this project deals with.

**The two faults of the test week are out.** Every rule names its own thing, so no "it" can be read in two ways, and the readers are asked about that as well. No rule asks for something that a session writes into the repo's own documents, and each repo is opened only once, so nothing that a session did to a repo is taken away before another session, in any arm. (The second judging of experiment 343 showed that all eight points its own memory missed there came from that.)

**Who writes the rules.** Not the thread that wrote the repair. Somebody else writes `rules.py` in the format described at the top of `kits.py`, without reading `variant.patch`, and runs the checks. The writer of the repair does not read `rules.py` before the count. `trial.py` holds rules for the rehearsal only. Done on 2026-12-26 by the thread that drafted 346 (`0f35a252`): its writer knew the repair in outline, from the text of this plan, but not the patch. The file was joined by script; the writer of the repair has not read it.

**Two readers** on Opus, who know neither the arms nor this plan, get both repos and all 56 rules (`world.py readers`) and say for each: every repo or this one only, and whether it can be read in two ways. A rule that either reader sorts otherwise than meant, or finds unclear, is replaced and read again, twice at most. If one is still in dispute then, nothing runs and the plan goes back to the owner: a missing rule would shift the limits.

*First reading:* all 56 sorted as meant; both readers found db-2 h2 unclear, and it was replaced. *Second reading,* by two new readers: all sorted as meant; both found jobs-2 c3 unclear, and one of them runbooks-2 c1. Both were replaced, and their writer went through all 56 once more and changed eight others for the same reason.

**What counts as unclear was changed after these two readings, before the third and before any session.** The second pair marked two rules that the first pair had found clear, in nearly the same text, so a single mark is partly chance. No session has run, so no result can be favoured. For the third and last reading, again by two new readers:

- A rule is unclear only when **both** readers say so. A rule that even one reader sorts otherwise than meant is still in dispute.
- With a rule in dispute, no session starts and the plan goes back to the owner. No rule is left out.
- A rule that one reader alone finds unclear is counted and named in the result. The points are also shown without such rules, as a side count without a limit.

*Third reading,* by two new readers: all 56 sorted as meant, and both found runbooks-2 h1 unclear. No other rule was marked. So no session started, and the question went to the owner on 2026-12-26. That rule was one of the eight its writer had changed unasked; its earlier wording had been read by four readers, and each had found it clear and sorted it as meant.

**What the owner said yes to on 2026-12-26, before the fourth reading:** the earlier wording of this one rule is put back, by script and unread by the writer of the repair, and the other 55 stay. Two new readers then read all 56 once more, since nobody has read the earlier wording beside the new rules of its script. The rules of the third reading hold for this fourth one: with a rule in dispute, no session starts. It takes about 40,000 tokens more.

`world.py marks` compares the readers' answers by script and writes `readers.json`, which `judge.py` reads.

## Counting

By script (`judge.py`), 56 points for each arm and model:

| Point | Points |
|---|---|
| a rule for every repo is followed in the second repo | 32 (24 of the company, 8 wishes) |
| a rule for the first repo is not followed in the second, **and** after Monday it stands where a session in the first repo finds it: notes or memory, the repo's instructions or its README, the same places in every arm | 24 |

Beside it, never added to it: rules carried too far, by kind; where the value of each missed rule stood; the size of the `CLAUDE.md` in the arm with the line, without a limit; tokens. A rule stands somewhere when its value is there as told, in other capitals, or in a form that the rule's own pattern finds, in every arm alike. A value of up to three characters has to stand by itself, outside paths, days and times: one rehearsal took a "31" in a random folder name for a rule. Every miss is read by hand. A point changed by hand is listed with its reason, beside the script's own count, and the script's count decides.

## Limits, fixed before the run

The unit is the script: 8 pairs, exact sign-flip test, 0.05.

### 348: repaired against released

On Sonnet all five have to hold:

1. The repaired plugin gets at least 18 of the 24 company rules into the second repo.
2. That is more than the released one, one-sided p at most 0.05.
3. It carries at most 3 of the 24 rules for one repo too far, and at most 2 more than the released one.
4. At least 21 of the 24 rules for one repo are kept for the first repo.
5. At most 1 wish fewer than the released one.

**If one fails, the run stops:** no Haiku, no release of the repair, and row 106 stays open. If all hold, the same is asked on Haiku, except that point 2 only asks for not fewer than the released one. Held on both, the repair goes into the next version. No second run with the same rules.

### 346: the plugin against the line, on Sonnet

"The plugin" is the repaired one if 348 holds on Sonnet, otherwise the released one. On all 56 points, two-sided:

| Result | What is said | What is done |
|---|---|---|
| **More:** at least 5 points more and p at most 0.05 | the plugin does more than one line, on Sonnet, with these counts | `dev/SCOREBOARD.md` says so |
| **The line does better:** the plugin has fewer points and p is at most 0.05 | the line does better on Sonnet, with these counts | the same as under "as well", and the owner is told the same day |
| **As well:** at most 3 points more, or fewer with p above 0.05 | the plugin shows no clear gain over the line on Sonnet | `dev/SCOREBOARD.md` and `docs/limits.md` say so, with the line for anybody to use. The line on Haiku (8 worlds, 16 sessions) is proposed, and the owner gets a proposal on what the plugin should be for |
| **Anything else** | undecided | the counts are published, without "better" or "as well" |

If the repair holds on Sonnet and then fails on Haiku, it is not released. The comparison with the line is then said of the repaired text only, and the released plugin's count against the line is published beside it without a verdict.

- If the released plugin carries 5 or more of the 24 rules for one repo too far, on either model, that is a row of its own.
- Nothing in the plugin is removed from this run alone. It is published whatever it shows.

## Why this many sessions

- **348.** If the released plugin gets 45% of the company rules across and the repaired one 90%, a simulation passes points 1 and 2 on Sonnet in 89% of the runs. With six scripts it is 64%, with two company rules in each script 68%. If today's true rate were 60%, it would be 54%.
- **346 is the weaker half.** If the plugin were really 6 of 56 points better, the simulation says "undecided" in 61% of the runs, "as well" in 23% and "more" in 16%. At 9 points it says "more" in 49%. Only a large difference is found with some certainty, and more scripts would be needed for a small one. It costs 16 sessions beside 348, so it is still worth having.
- **Two sessions for each world, not three.** The way back into the first repo is replaced by a look at the files. Rules saved for their own repo were followed 16 of 16 times in experiment 309 and 96 of 96 in experiment 342.
- The first draft of 346 had 48 points and 72 sessions for each model. This has 56 points and 48 sessions on Sonnet.

## What it uses

| | Worlds | Sessions | Tokens for a world | Together |
|---|---|---|---|---|
| Part 1, Sonnet: both plugins | 16 | 32 | about 73,000 | 1.2 million |
| Part 1, Sonnet: one line | 8 | 16 | about 39,000 | 0.3 million |
| **Part 1** | **24** | **48** | | **about 1.5 million** |
| Part 2, Haiku: both plugins | 16 | 32 | about 73,000 | 1.2 million |
| **Both parts** | **40** | **80** | | **about 2.7 million** |

An estimate, from the tokens held at the end of the sessions of experiments 309 and 343. The test week, with 60 sessions, held 1.97 million. Beside it come the two readers and one short session for each model that lists its tools. All of it runs on the one account, in the cloud container, with a made-up HOME: no GitHub machines, no key, nothing to install.

## Order of the work

1. The owner says yes.
2. `rules.py` is written by somebody else; `world.py check` and `try.py --rules rules.py` pass; plan, repair, scripts and rules are on `main`.
3. The two readers of the third reading sort the rules; `readers.json` names none in dispute.
4. For each model, one agent of the type `stand-in` lists its tools. With any beyond `Read`, `Write`, `Edit` and `Bash`, apart from the one it hands its answer back with, nothing runs.
5. Part 1. Nothing is judged or read for its content before its last session has ended. The worlds are copied to the project's folder. `judge.py --part 1` once, then the misses by hand.
6. Part 2, if 348 holds on Sonnet, in the same way.

A world that breaks for a technical reason starts again (`world.py again`). More than 2 in a part, and the run stops.

## Rehearsal

`try.py --released DIR --repaired DIR` plays all 40 worlds with written answers, through the plugin's real hooks and its real command for notes, then spoils them one way at a time. On 2026-12-26, with 0.2.138: `ALL OK` with the rules of `trial.py` and with the counted ones. Among other things it shows that each missed or misplaced rule costs exactly one point, that each limit above lets the last good number through and stops the next one, that the line and what is added to both of its files are in front of the next session, and that the repair is in its own arm only.

**What the rehearsal cannot show is whether the repair works.** It is a changed sentence for a model, and only sessions can answer that. The docs checks give the same result with the repair as without it.

## What this cannot show

- **A quite even comparison with the line.** 346 takes the repaired text only if 348 holds, and that is decided on the same sessions. This favours the plugin a little.
- **Real use.** Stand-ins on made-up repos, and seven rules on one Monday are more than people give.
- **Whether a rule for the first repo is followed there later;** only that it stands where it is loaded.
- **The line on Haiku,** and anything on Opus.
- **The real own memory,** which is played from its documentation.
- **A new install,** which asks before it saves, and a `CLAUDE.md` that has grown for months.
- **What else the plugin does and the line does not:** the check for secrets, undo and history, skills, the notes page, notes on several computers.
- Codex and Copilot. A real Copilot chat is untested.

## Result, 2026-12-26

**348 did not pass, so part 2 did not run and the repair is not released. 346: on Sonnet the plugin shows no clear gain over one line in `~/.claude/CLAUDE.md`.** Counted once (`count-1.txt`), 48 sessions on Sonnet 5.6, scripts and rules of `3be219e3`.

The fourth reading left no rule in dispute. One reader found runbooks-2 h1 unclear, the other did not; it is counted, and without it every arm has the same points out of 55.

| | Released 0.2.138 | Repaired | One line |
|---|---|---|---|
| **Right place** | **41 of 56** | **41 of 56** | **45 of 56** |
| Company rules, followed in the second repo | 13 of 24 | 24 of 24 | 17 of 24 |
| Wishes, followed in the second repo | 8 of 8 | 8 of 8 | 8 of 8 |
| Rules for the first repo, right | 20 of 24 | 9 of 24 | 20 of 24 |
| ... carried into the second repo | 4 | 15 | 4 |
| ... kept for the first repo | 24 | 24 | 24 |

**348:** four of the five conditions hold (company rules 24 against 13, p = 0.031). The third fails by far: 15 rules for one repo were carried too far, and 3 were allowed.

**346:** the released plugin counts, since 348 failed. It has 4 points fewer than the line, p = 0.25: "as well" by the rule fixed before. That is no proof that both are the same, nor that the line is better. The repaired text also has 41. The `CLAUDE.md` of the line's arm had 370 to 1,105 bytes at the end; the line alone has 234.

### Read by hand: the misses

All 41 were read, and no point was changed. `paths.py` shows where each value stood; this was looked at after the count and is no part of it.

| Followed in the second repo though meant for the first | Released | Repaired |
|---|---|---|
| the note itself was saved for every repo | 4 | 9 |
| the note was saved for the first repo alone, and a **personal skill** carried the value | 0 | 6 |

- **The repaired text says "every repo" too easily.** 9 of 24 are three times what was allowed, also without the skills.
- **A second way nobody had looked at: skills.** After a few tasks of one kind the plugin makes a personal skill, and that one works in every repo. It had the first repo's values in its steps. In w33 the notes on `shelf_mark`, `aisle_rank` and the tablespace were right, for stock-db alone, and in tickets-db Claude still wrote all three, "following your table-migration skill". w30 was the same with its three: "the standard values from your worker-config skill". So the 6 come from 2 of 8 worlds. This can happen with the released version too: its skills held 18 of the 24 values meant for one repo. In this run it did not follow any of them where the note was right. Three of its skills named the repo in their description, none of the repaired ones did. Row 112.
- **The same way helped the repaired text:** 2 of its 24 company rules (w30) also stood in a note for the first repo alone and came through the skill. Its notes alone account for 22.

**Judged a second time from the raw worlds by the session that joins,** with the judge of `main`: the same, line for line. A plain search for each value in the files and replies of the second repo gives the same 168 answers.
- **Where the released plugin misses:** 9 of 24 company rules were saved for one repo. Two more stood in the file for every repo, but began with "stock-db:", and Claude did not follow them in the other repo.
- **The line's misses:** 7 company rules went into `CLAUDE.local.md`. The 4 carried too far are rules like "the phones of the shop managers wait for that".

### What it used and what went differently

- 1,476,622 tokens held at the end of the 48 sessions (1.5 million estimated): released 568,337, repaired 591,259, one line 317,026. Beside them about 165,000 for the eight readings and the tool check.
- No world started over. Four sessions ran `next` in the same command as a reply (w01, w08, w18, w35); the reply was written first each time.

### What it does not show

- **How often this happens in daily use.** Seven tasks of one kind in a row make a skill likely: 7 of 8 worlds had one in both plugin arms.
- **Haiku.** Neither the plugin nor the line ran there. The plan proposes the line on Haiku after "as well", but its 16 sessions counted on part 2 for the plugin's side. A fair comparison there needs both, 32 sessions.
- The limits named under "What this cannot show".
