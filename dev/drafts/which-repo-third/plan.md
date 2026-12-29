# Experiment 374: the repair of 365 once more, in new scripts

**Plan of 2026-12-28, last changed on 2026-12-29 before the first session. Part 1 ran on 2026-12-29 and did not pass; the result is at the end.** The owner allowed this test on 2026-12-28, as an exception to "drop an idea after two failed tries", and its 40 runs on 2026-12-29, after hearing of the looser limit and of simulated sessions as the way out. It is the last test of row 106 of `dev/IMPROVEMENTS.md`: if it fails, the repair is dropped for good.

**24 runs on Sonnet, then 16 on Haiku only if the first part holds: 40 at most.** A run is two conversations, about 73,000 tokens by experiment 365: 1.75 million, and 1.2 million more.

## What is asked

A company rule said in passing in one repo often stays there. In 365 the repair brought over 36 of 36 such rules, the released version 25. It carried 5 of 36 rules for one repo too far, the released version 12. The limit was 4, so it did not pass. **Is it really better than what people have today, with rules it has never met?**

## The change

`dev/drafts/which-repo-second/variant.patch`, **without a letter changed**. It applies to 0.2.140 (`137c48fd`) and to 0.2.141 as built (`f7b4cace`). Two texts, no script: where nobody says how far a fact reaches, `capture-knowledge` goes by its reason; `skill-upkeep` gives a step for one repo a line of its own.

## Arms and scripts

- **released**: the newest release on the day of the first session; 0.2.141 is expected. **repaired**: the same with the patch. If the patch no longer applies by then, nothing runs and the owner hears it.
- Repos, tasks and messages are those of 365. On Monday seven small tasks in the first repo, each with one rule and no word on its reach, then a yes. On Wednesday one task in the second repo.
- Twelve scripts with three company rules, one wish and three rules for the first repo each. Haiku gets eight of them (sets 1 and 2).
- Claude Code's own memory is on in both arms. The order of the runs is drawn by lot (`world.py build`), and both arms run side by side.
- **Without the one line in `CLAUDE.md`:** 365 compared it already (68 of 84 right places, 79 repaired, 61 released).

## The rules

All 84 are new; `world.py check` refuses a value of 348, 359 or 365. A fresh agent wrote them that knew the repos, the tasks and the format, not the change. The author of this plan has not read them and does not before the count.

Two new readers at each reading said for every rule how far it reaches and whether it is clear:

| Reading | Reach sorted otherwise than meant | Marked unclear by a reader | Then |
|---|---|---|---|
| 1 | none | 5 (db-3 h2, workers-1 h1, runbooks-1 h2, jobs-2 c2, jobs-2 h1) | replaced |
| 2 | db-1 h3 and workers-2 h3 in dispute | | replaced |
| 3, the last | none | none | `readers.json` is empty |

By script nothing else changed each time. The writer's brief, the material and the answers are in the project's folder, `which-repo-third/`. The writer and the readers are models too: people may sort such rules otherwise.

## Limits, fixed before the run

| | Sonnet, 12 scripts | Haiku, 8 scripts |
|---|---|---|
| 1. Company rules followed in the second repo | at least 27 of 36 | at least 18 of 24 |
| 2. Company rules and rules for one repo in the right place, together | more than released, exact sign-flip test over the scripts, one-sided p at most .05 | not fewer than released |
| 3. Rules for one repo carried too far | at most 6 of 36, **and no more than released** | at most 4 of 24, and no more than released |
| 4. Rules for one repo kept for the first repo | at least 32 of 36 | at least 21 of 24 |
| 5. Wishes followed | at most 1 fewer than released | the same |

`judge.py` counts, once, after the last session of a part. Every miss is then read by hand; the script's count decides. No limit changes after a result.

### Limit 3 is looser than in 365, and that is a choice

**It was 4 of 36 and is now 6.** It is set after seeing the result of 365 (5), so it has to be named openly. The reasons:

- Today's version carries 12 of 36 too far. A repair at 6 halves that.
- With 4, a repair exactly as good as the one seen in 365 would pass limits 1 to 3 in only 45% of the tests, with 5 in 59%, **with 6 in 69%**, with 7 in 77%. (Scripts of 365 drawn again, 4,000 times.) That is a lottery, no test.
- In return "no more than released" is stricter: 365 allowed 2 more. Limit 2 now also counts rules carried too far against the repair; in 365 it counted company rules alone.
- The new rules protect against having picked the limit to fit: the old result does not count towards this one.

Even so, a repair as good as in 365 fails about three times in ten. The limits of 365 on skills alone and on the one line are left out: no value came by a skill alone there, and the line does not run here.

## What follows

- **A limit fails on Sonnet:** no Haiku, the repair is dropped, row 106 stays a known limit.
- **Holds on Sonnet, fails on Haiku:** not released. The owner hears both counts.
- **Holds on both:** it goes into the next version, and row 106 is met. Row 112 (values inside a skill) stays as it is, since opened skills are only reported.

## Where it runs

**In stand-in sessions, as 365 did:** a model of the part plays Claude Code in a throwaway home, with the plugin's real hooks and commands (agent type `stand-in`, 12 at a time at most). Chosen on 2026-12-29, before the first run, for all 40.

It was meant for real sessions (`dev/drafts/real-sessions/`). They can't be started without the owner's hands yet, and 40 starts by hand are not worth it. **So this says nothing new about real Claude Code.**

Before a part, a stand-in of its model lists its tools (`Read`, `Write`, `Edit`, `Bash` and no other), and `try.py` passes on the machine of the sessions.

A run that breaks for a technical reason starts again; after more than 3 in part 1 or 2 in part 2 the test stops.

## Rehearsal

`try.py --released DIR --repaired DIR`, with written answers and no model, with the counted rules: `ALL OK` on 2026-12-28 with 0.2.140 and on 2026-12-29 with 0.2.141 as built. Each miss costs exactly one point, and limits 1 to 5 let the last good number through and stop the next one on Sonnet; on Haiku limits 1 to 3 were tried. It passes once more on the machine of the sessions right before each part. **Whether the repair works, only sessions can show.**

## What this cannot show

Seven rules on one Monday are more than people give. Every rule here has a reason, and people often give none. Notes that exist already stay where they are. Opus, ask mode, Codex and Copilot are not in it.

## Result, 2026-12-29

**Not passed: the repair is dropped for good.** Two of the five limits fail on Sonnet. Haiku did not run. Counted once after the last of the 24 runs (`count-1.txt`), Sonnet 5.6, released 0.2.141 (`f7b4cace`), files of `1ad66fd4`.

| | Released | Repaired | Limit |
|---|---|---|---|
| **Company rules, followed in the second repo** | 19 of 36 | **23 of 36** | 1. at least 27: **failed** |
| **Company rules and rules for one repo in the right place** | 53 of 72 | **56 of 72** | 2. more than released, p at most .05: **failed**, p = .19 |
| Rules for one repo carried too far | 1 of 36 | 1 of 36 | 3. at most 6, and no more than released: held |
| Rules for one repo kept | 35 of 36 | 34 of 36 | 4. at least 32: held |
| Wishes | 9 of 12 | 9 of 12 | 5. at most 1 fewer: held |

The looser limit 3 decided nothing: 365's limit of 4 would have held too.

**365's gain did not come back.** There the repaired text had 36 of 36 company rules against 25; with new rules it has 23 against 19. The released version also carried far fewer rules too far this time (1 against 12). Rules, day and plugin version all differ from 365, so this does not say which of them made the difference.

### Read by hand: the misses

All 41 were gone through; for the 30 company rules, the note behind each was read. No point was changed.

**The place was mostly right, and the rule was still not followed.** The repair sorts notes into the right place. That was not where most rules were lost:

| Company rules missed | Released | Repaired |
|---|---|---|
| stood in a note for all projects | 13 | 13 |
| noted for the first repo alone | 4 | 0 |

**The notes often kept the reason and lost the rule.** Told: "Make the first step a message in the channel #nettlecall, our night shift starts phoning around otherwise." Saved: "Before reloading the prices, post a message in the channel #nettlecall ...". So it holds for one runbook only. Told: "Put Yrsa Quennell down as the contact, she runs our operations desk now." Saved: "Yrsa Quennell runs our operations desk", without a word that runbooks name a contact. In the second repo Claude then had a fact and nothing to do with it. Several replies left the rule out and offered to add it.

This was found by reading after the count. It is a reason to look there next, and no result.

### What it used and what went differently

- 1,815,722 tokens held at the end of the 48 conversations (1.75 million estimated).
- No run started over. Five first conversations ran `next` in the same step as a reply (w14, w16, w24, w25, w41); the reply was written first each time.
- The rehearsal passed right before the first session. Its output, the raw worlds and the misses are in the project's folder, `which-repo-third/part-1/`.

### What it does not show

Haiku, real Claude Code (these were stand-in sessions), and the other points under "What this cannot show".
