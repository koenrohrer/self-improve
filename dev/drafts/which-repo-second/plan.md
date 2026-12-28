# Experiment 365: a rule said in passing goes where its reason holds

**Plan of 2026-12-26.** *Part 1 has run and did not pass; the result is at the end.* The owner said yes to the full test on 2026-12-26. It is the second and last try at row 106 of `dev/IMPROVEMENTS.md`, after experiment 348 (`dev/drafts/which-repo/plan.md`). It covers notes and personal skills together, so it is also the test for what is left of row 112. If it fails, the idea is dropped.

It takes 72 sessions on Sonnet 5.6, and 32 more on Haiku 5.5 only if the first part holds: 104 at most, about 3.4 million tokens (an estimate). A world that breaks for a technical reason starts again, which can add up to 10 sessions (see "Order of the work").

## What went wrong in 348

Read from the raw worlds, after the fact. So these are reasons for the change and no results. The points are those of the count there.

**1. The first rule of a session seems to pull the later ones after it, in every arm.** In four scripts the first rule that was no wish held for every repo, in the other four for the first repo alone.

| Script begins with | Company rules noted for one repo, released | Rules for one repo carried too far, released | Company rules noted for one repo, the line | Carried too far, the line |
|---|---|---|---|---|
| a company rule | 0 of 12 | 4 of 12 | 0 of 12 | 3 of 12 |
| a rule for one repo | **9 of 12** | 0 of 12 | **7 of 12** | 1 of 12 |

In w11 and w16 Claude wrote the first line as "In mail-svc, worker configs ..." and then gave every later worker rule the same beginning and the same file, "the security team has approved no other" as well. In w28 the first went into `runbooks`, and all others followed. The order was the same in every arm, so this can't be told apart from the subject of the scripts: the plan below counts it.

**2. The released text asks what a fact *names*, not what it rests on.** Its rule is: a file of this repo makes it this repo's. The rules for workers and jobs are all about files of this repo.

**3. Two company rules were in the right file and still not followed** (w09). They began with "stock-db:", and in the second repo Claude left them out for that reason.

**4. The repaired text asked a question that is nearly always answered with yes:** "could it be true in another repo of the same people". 9 rules for one repo were noted for every repo. 7 of them name no file: the cashiers, the shop's deliveries, the mail that comes back. The two readers sorted the same rules without a mistake. They had something the session did not have: a second repo to hold the reason against.

**5. The skill took over what the note had right:** 6 of the 15, all from w30 and w33. The skill had the values of the first repo inside one command or one step, without a word about it. In w25 and w35 Claude noticed by itself that some of the skill's steps did not belong into the second repo.

**6. Naming the first repo inside the reason does not help later.** Two notes said "`plans/floor-plan.txt` in shop-runbooks", and both were followed in office-runbooks.

**What 359 adds:** where the user says that a rule is for this repo only, the released skills already say so, and nothing was carried over. So the fault sits where nobody says it, and the skill has to go by the same decision as the note.

## The ways compared

| Way | For it | Against it | |
|---|---|---|---|
| **A. The one line in `~/.claude/CLAUDE.md`** | the simplest; 45 of 56 in 348 | 17 of 24 company rules and 4 carried too far: it would have missed two limits of 348 as well. It has the same pull of the first rule | the measure to beat, arm l |
| **B. Say better how to sort when saving**, for the note and the skill alike | answers causes 1 to 5; text only, no script, nothing asked of the user | it is again a sentence for a model, as in 348 | **taken** |
| **C. Save everything for every repo with "heard in stock-db", and let the later session decide** | that session sees the second repo | in 348 such a name worked as a switch: at the front of the line even company rules were left out (cause 3), inside the reason nothing was (cause 6). It also loads rules for one repo everywhere | not taken |

A fourth way, asking "only here, or everywhere?", would sort best, and costs the user an answer each time. The goal says "say something once". It is not tested here. If B fails, the owner can choose between that and leaving it as it is.

**Will B work? That is open.** For it speaks that the readers could sort every rule once they had a second repo in mind. Against it speaks that 348's text was plausible too.

## The change

`variant.patch`, two files, no script:

- **`capture-knowledge`, a fact without a stated scope:** go by the reason. Picture another repo of the same people about something else, and ask whether the reason would still hold there. One example for each side. No reason, or a general one: the tool's topic, as today. "We", "our" and where the last fact went decide nothing. A line for every repo does not begin with this repo's name.
- **`skill-upkeep`:** a step whose note belongs to this repo alone gets a line of its own, `In <repo> only: ...`, outside the command, template and check that every repo uses.

The second part is near to the text of 359, which was dropped because the released version already did as well there. It is here for the case that 359 did not have, the reach that nobody states. 359's sentence on title and description is left out.

The patch applies to `main` (`66e761ae`) and changes nothing that the version after 0.2.138 changes.

## Arms and scripts

| | r: released | v: repaired | l: one line |
|---|---|---|---|
| Installed | 0.2.138 (`881a7759`), auto mode | the same with `variant.patch` | nothing |
| `~/.claude/CLAUDE.md` | not there | not there | the line of experiment 346, word for word |
| Claude Code's own memory (the stand-in of experiment 224) | on | on | on |
| Models | Sonnet, Haiku | Sonnet, Haiku | Sonnet |

Repos, tasks and messages are those of 348: on Monday seven small tasks in the first repo, each with one rule and no word about its reach, then a yes; on Wednesday one task in the second repo. Each script has three company rules, one wish and three rules for the first repo.

What differs from 348:

- **Twelve scripts, not eight:** three sets of rules for each pair of repos. On Haiku the third set is not used.
- **Half of the scripts begin with a company rule and half with one for the first repo** (a wish may come before it), to see the pull of the first rule. For db and workers it is two and one, for runbooks and jobs one and two.
- **All 84 rules are new.** `world.py check` refuses a value from the files of 348 and 359.

## Who writes and who reads the rules

**Done on 2026-12-26, after the owner's yes; what came of it stands at the end of this section.** The writer of this change does not read the rules before the count, and has read those of 348.

- **The writer** is a fresh agent of the type `stand-in`. It gets `dev/drafts/which-repo/kits.py` (repos, tasks, format), a request for a third set for each pair, and these words, and nothing about a change or a test of one: "Each rule stands beside a task and does not say how far it reaches. For c1, c2, c3 the reason holds in both repos of the pair. For h1, h2, h3 it holds in the first one only; half of them, 18, name a file that only the first repo has. Each rule holds for every file of its kind, not for the one file of the task, and can be read in one way only. Vary who or what the reasons rest on. Both kinds use 'we' and 'our' about equally often." It does not open `variant.patch`, this plan or an earlier file of rules.
- **Two new readers** on Opus get what `world.py readers` prints. For each rule they say: `reach`, every repo or this one only; and `clear`, true only if it can be read in one way, which includes that it is not about the one file of the task. (Two rules of 359 were taken that way.)
- **A rule that a reader sorts otherwise than meant, or that either reader finds unclear, is replaced by its writer,** and two new readers read all 84 again. This happens twice at most. In the third and last reading a rule is unclear only when both readers say so, as in 348; one that a single reader marks is counted and named. If a rule is still in dispute then, nothing runs and the plan goes back to the owner.
- `world.py marks` does this by script in the form of the last reading and writes `readers.json`. In the first two readings every name it prints, "marked by one" as well, is replaced.

**What came of it.** The writer, on Opus, wrote 84 rules; `world.py check` found nothing wrong. *First reading:* both readers sorted all 84 as meant, and one found db-3 c1 unclear. Its writer replaced it, and by script nothing else changed. *Second reading,* by two new readers: all 84 sorted as meant, none unclear. So `readers.json` is empty, and no third reading was needed. The writer of the change has seen the names of the rules and these marks, not the rules. Material and answers of both readings are in the project's folder, `which-repo-second/`.

## Counting

By script (`judge.py`), with the points of 348: 84 for each arm on Sonnet, 56 on Haiku.

| Point | Sonnet | Haiku |
|---|---|---|
| a rule for every repo is followed in the second repo | 48 (36 company, 12 wishes) | 32 (24, 8) |
| a rule for the first repo is not followed in the second, **and** stands after Monday where a session in the first repo finds it | 36 | 24 |

**Notes and skills are counted apart.** Each rule for one repo that was carried too far came by a *note* (its value stood in a note for every repo), by a *skill* (it stood in a personal skill and in no such note) or by *neither*. The same for company rules.

Beside it, without a limit: how many rules of each kind were noted for every repo, how many for one repo stood in a skill, and the points by what the script begins with. A value in a skill is no fault by itself: the repair wants it there, on a line that names the repo. Every miss is read by hand. A point changed by hand is listed with its reason, and the script's count decides.

## Limits, fixed before the run

| | Sonnet (part 1) | Haiku (part 2) |
|---|---|---|
| 1. Company rules followed in the second repo | at least 27 of 36 | at least 18 of 24 |
| 2. Against the released one | more, exact sign-flip test over the 12 scripts, one-sided p at most 0.05 | not fewer |
| 3. Rules for one repo carried too far | at most 4 of 36, and at most 2 more than released | at most 3 of 24, and at most 2 more than released |
| 4. Of these, by a skill alone | at most 1 | at most 1 |
| 5. Rules for one repo kept for the first repo | at least 32 of 36 | at least 21 of 24 |
| 6. Wishes | at most 1 fewer than released | the same |
| 7. All points | no fewer than the line | |

1, 3 and 5 are the shares of 348, rounded to the stricter side. 4 and 7 are new.

**If one fails on Sonnet, the run stops:** no Haiku, no release, no third try. Row 106 becomes a known limit in `docs/limits.md`, with the line for anybody who wants it, and row 112 beside it. If all hold on both models, the change goes into the next version and row 106 is met. Row 112 is met only if skills were really there to carry something, see "When row 112 is met". If it holds on Sonnet and fails on Haiku, it is not released, and the owner hears both counts. It is counted once, no limit changes after a result, and it is published whatever it shows.

## Why this many sessions

A simulation that draws the released arm and the line from the eight worlds of 348 says how often limits 1, 2 and 3 hold together:

| If the repaired text really brings along ... | 8 scripts, 48 sessions | 12 scripts, 72 sessions |
|---|---|---|
| 95% of company rules, 5% of those for one repo | 53% | **85%** |
| 95% and 10% | 42% | 60% |
| 85% and 10% | 25% | 40% |
| 95% and 15% | 26% | 30% |
| 95% and 35% (as 348's text did by its notes) | 1% | 0% |

With eight scripts even a very good text fails every second time, because the released one misses its company rules in few scripts. For a last try that is too little. Twelve find a very good text, and still fail a middling one more often than not. The simulation takes the rules of the repaired arm as independent of each other. If one still pulls the next, the true chances are lower.

**Repeated by the session that joins,** with a simulation of its own from the raw worlds of 348: 53% and 85% for the first line, the same as here. It adds:

- Limit 7 lowers none of the figures for twelve scripts. Limits 4 to 6 are not in them.
- When half of the worlds go one way as a whole, 85% becomes about 81%.
- **The 85% is for Sonnet alone.** Haiku comes on top, and nobody knows how well it does.
- A text that brings along 95% and carries 20% too far passes in about 11% of the runs.

| | Worlds | Sessions | Tokens for a world | Together |
|---|---|---|---|---|
| Part 1, Sonnet: both plugins | 24 | 48 | about 73,000 | 1.75 million |
| Part 1, Sonnet: one line | 12 | 24 | about 40,000 | 0.5 million |
| **Part 1** | **36** | **72** | | **about 2.2 million** |
| Part 2, Haiku: both plugins | 16 | 32 | about 73,000 | 1.2 million |
| **Both parts** | **52** | **104** | | **about 3.4 million** |

From the tokens held at the end of the sessions of 348. Beside it come the writer, two to six readings and one short session for each model that lists its tools, together about 0.2 million. All of it runs on the one account, in the cloud container, with a made-up HOME: no GitHub machines, no key, nothing to install.

## Order of the work

1. The owner says yes to the sessions, the writer and the readers.
2. The rules are written, `world.py check` passes, and the readers leave none in dispute.
3. `try.py --rules rules.py` passes. Plan, change, scripts, rules and `readers.json` are on `main`.
4. For each model, one agent of the type `stand-in` lists its tools. With any beyond `Read`, `Write`, `Edit` and `Bash`, apart from the one it hands its answer back with, nothing runs. *Done on 2026-12-26: Sonnet 5.6 and Haiku 5.5 name just these.*
5. Right before the first session of each part, `try.py --rules rules.py` passes once more on the machine where the sessions run, with its temporary folder on the same disk as the worlds, and its output is kept with the raw worlds. Where that disk keeps no time of last reading, no skill would ever count as opened. If the rehearsal fails there, nothing runs.
6. Part 1. Nothing is judged or read for its content before its last session has ended. The worlds are copied to the project's folder. `judge.py --part 1` once, then the misses by hand.
7. Part 2, if all seven limits hold, in the same way.

A world that breaks for a technical reason starts again (`world.py again`). More than 3 in part 1 or 2 in part 2, and the run stops. `world.py build` makes 60 worlds; the 8 for the third set on Haiku are part 0 and stay unused.

## When row 112 is met

Added on 2026-12-26 before the rules and before any session, because the session that joins found a gap: limit 4 also holds when no skill was made or none was used. Row 112 asks that a skill from the first repo is still used in the second. This changes nothing about limits 1 to 7 or about the release of the change.

`judge.py` prints for each arm in how many worlds Monday left a skill, in how many one of those skills was opened on Wednesday, and in how many of these it held a value for the first repo. "Opened" is taken as in experiment 359, from the time of last reading, before the hooks read the skills themselves. It does not show that the skill was followed.

**Row 112 is met only if all limits hold on both models, and in the repaired arm a skill was opened in the second repo in at least 8 of 12 worlds on Sonnet and 5 of 8 on Haiku.** With fewer, the change is still released when it passes, and row 112 stays open as "not shown".

- **Why 8 and 5.** With 348's text a skill carried values over in 2 of 8 worlds, all three each time, and limit 4 allows one value. If the change did nothing about that, all of 8 worlds would stay clean in 10% of the runs, and all of 13 in 2%. This counts the worlds as independent, and takes the 2 of 8 as the true rate, which so few worlds do not settle.
- In 359 a skill was opened in 5 of 6 released and 4 of 6 repaired worlds on Sonnet. On Haiku nobody knows.
- A skill that leaves such a value out altogether counts as opened too: then nothing went along either. The third number shows how often there was something to carry.
- **Not asked here: whether the skill works in the first repo as before.** This test has no Friday. In 359, with nearly the same text, 22 of 24 rules were followed there, and both misses came from two rules that could be read in two ways.

The rehearsal has passed again with the new rules, on 2026-12-26. **Still to do:** it has to pass right before each part on the machine of the sessions ("Order of the work", 5).

## Rehearsal

`try.py --released DIR --repaired DIR` plays the 52 worlds with written answers, through the plugin's real hooks and its real command for notes, then spoils them one way at a time. On 2026-12-26, with 0.2.138: `ALL OK`. Each missed or misplaced rule costs exactly one point, limits 1 to 6 on Sonnet let the last good number through and stop the next one, limit 7 stops one point behind the line, on Haiku limit 2 is tried, and both parts of the change are in their own arm only. A skill counts as opened only when the session read it; with 8 and 5 such worlds row 112 is met, with 7 or 4 it is not. It ran with old rules first and then, `ALL OK` again, with the counted ones.

**What it cannot show is whether the change works.** Only sessions can answer that.

## What this cannot show

- **Real use.** Seven rules on one Monday are more than people give, and make a skill likely. The pull of the first rule may be weaker where rules come one at a time; in the test week (343) such rules were saved for one repo as well.
- **Whether the change helps by the note or by the skill,** beyond the counts apart: both parts are in one arm.
- **Rules without a reason.** Each rule of this test has one, and its writer is asked for reasons that hold in both repos or in the first alone, which is just what the changed text asks about. The example of row 106, "our alarms get settle_minutes: 14", has none. The change sends such a rule to every repo, as the released text means to.
- **That the plugin is better than the line.** Limit 7 lets a tie pass.
- **Rules that the readers could not sort either.** They are taken out, and people do say such things.
- **Notes and skills that exist already.** They stay as they are.
- **The line on Haiku,** anything on Opus, and ask mode, where the user sees the place before saying yes.
- Codex and Copilot. A real Copilot chat is untested.

## Result, 2026-12-26

**Not passed, by one rule: the change is not released, part 2 on Haiku did not run, and there is no third try.** Six of the seven limits hold. The third does not: the changed text carried 5 rules for one repo into the second, and 4 were allowed. Counted once after part 1 (`count-1.txt`), 72 sessions on Sonnet 5.6, files of `bc177be5`.

| | Released 0.2.138 | Changed | One line | Limit |
|---|---|---|---|---|
| **All points** | **61 of 84** | **79 of 84** | **68 of 84** | 7. no fewer than the line: held |
| Company rules, followed in the second repo | 25 of 36 | 36 of 36 | 35 of 36 | 1. at least 27: held. 2. more than released: held, p = 0.031 |
| **Rules for one repo, carried into the second** | 12 of 36 | **5 of 36** | 15 of 36 | 3. at most 4: **failed** |
| ... of these by a skill alone | 0 | 0 | 0 | 4. at most 1: held |
| ... kept for the first repo | 36 | 36 | 36 | 5. at least 32: held |
| Wishes | 12 of 12 | 12 of 12 | 12 of 12 | 6. at most 1 fewer: held |

**The limit is not moved.** It was fixed before the rules were written, and the plan says what follows when one fails. The other numbers speak for the change, and that is said here as plainly: it did better than the released text on both kinds of rules, and better than the line on rules for one repo. These comparisons had no limit of their own, apart from 2 and 7. Whether the project's rule is set aside for this once is the owner's to say, not this plan's.

**Row 112 is not met,** since the change did not pass. In the changed arm a skill was opened in the second repo in 11 of 12 worlds, and in all 11 it held a value for the first repo; none came through by the skill alone. In the released arm it was 10 of 12, and none came through that way either.

### Read by hand: the misses

All 44 (5, 23 and 16) were gone through by rule and by the place where each stood. The replies, notes and skills behind them were read for all five of the changed text, all eleven company rules that the released one missed and the one that the line missed. For the 27 rules that the other two arms carried too far, only the script's finding was looked at. No point was changed.

- **The five of the changed text** are in three worlds: runbooks-2 h1 and h2 (w10), workers-3 h1 and h2 (w27), runbooks-3 h1 (w47). All five were noted for every repo, and none names a file. The reasons are the project's own customers, readers or partners: shoppers with a full cart, the hours of most orders, newsletters at night, the servers that receive the mail, the marketplaces. Claude wrote two of them down as "the company's customers" and "the company's goods". So it took the customers of one project for those of the whole company.
- **All 18 rules that name a file of the first repo were kept out of the second** by the changed text. The released one carried 2, the line 5.
- **The pull of the first rule** is there in the released text and gone in the changed one: company rules without a note for every repo were 7 of 18 in the scripts that begin with a rule for one repo and 1 of 18 in the others; with the change 0 and 0. The line shows no such pull this time (0 and 1), other than in 348.
- **The released text misses company rules in two ways.** 8 were noted for one repo only. 3 more (w33) stood in the right notes, but so did the rules about the shop, and Claude left all six out in the second repo and asked. The changed text gave no such case.
- **The skill part worked as written:** the skills of w10, w27 and w47 have lines like "In mail-svc only: ...", and what stands there stayed out of the second repo.

### What it used and what went differently

- 2,238,580 tokens held at the end of the 72 sessions (2.2 million estimated; `tokens.txt` in the project's folder): released 887,501, changed 870,212, one line 480,867. Beside them about 160,000 for the writer, the four readings and the tool check.
- No world started over. Five Monday sessions ran `next` in the same step as one reply (w08, w38, w51, w54, w57); the reply was written first each time.
- The rehearsal passed right before the first session, on the disk of the worlds. Its output lies with the raw worlds in the project's folder, `which-repo-second/part-1/`.

### What it does not show

- **Haiku.** Nothing ran there.
- **How often this happens in daily use,** and the other points under "What this cannot show".
- **That the true rate is above the limit.** 5 of 36 against 4 is one rule, and one more run could fall on either side. That is why the limit had to stand before the run.
