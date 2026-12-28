# Experiment 374: the repair of 365 once more, in new scripts

**Plan of 2026-12-28. Nothing has run.** The owner allowed this test on 2026-12-28, as an exception to "drop an idea after two failed tries". The sessions start only after the owner's yes to this plan. It is the last test of row 106 of `dev/IMPROVEMENTS.md`: if it fails, the repair is dropped for good.

**24 runs on Sonnet, then 16 on Haiku only if the first part holds: 40 at most.** A run is two conversations, about 73,000 tokens by experiment 365: 1.75 million, and 1.2 million more. Real sessions may take more.

## What is asked

A company rule said in passing in one repo often stays there. In 365 the repair brought over 36 of 36 such rules, the released version 25. It carried 5 of 36 rules for one repo too far, the released version 12. The limit was 4, so it did not pass. **Is it really better than what people have today, with rules it has never met?**

## The change

`dev/drafts/which-repo-second/variant.patch`, **without a letter changed**. It applies to the released 0.2.140 (`137c48fd`). Two texts, no script: where nobody says how far a fact reaches, `capture-knowledge` goes by its reason; `skill-upkeep` gives a step for one repo a line of its own.

## Arms and scripts

- **released**: the newest release on the day of the first session, today 0.2.140. **repaired**: the same with the patch. If the patch no longer applies by then, nothing runs and the owner hears it.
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

Meant for the real cloud sessions of `dev/drafts/real-sessions/`. They have to be able to do this, or the judge has nothing to count:

1. both repos of a script in one machine, and the second conversation in the other repo with the first one's `~/.claude`;
2. the plugin of the arm, and the model of the part;
3. the messages word for word, one after the other;
4. afterwards the files in the layout of `judge.py`: `snaps/S1-8/home/.claude`, `snaps/S1-8/work/<repo>`, `snaps/S2-1/work/<repo>`, `replies/S2-1.md`, `opened-S2.json` (`[]` where nobody can tell);
5. **no start by hand.** 40 runs that the owner has to start one by one are not worth it.

**If the trial shows that one of these does not work, the test runs with stand-in sessions, as 365 did:** a model that plays Claude Code in a throwaway home, with the plugin's real hooks and commands. That is ready today. Then it says nothing new about real Claude Code. The place is chosen before the first run and holds for all of them; the two are never mixed.

A run that breaks for a technical reason starts again; after more than 3 in part 1 or 2 in part 2 the test stops.

## Rehearsal

`try.py --released DIR --repaired DIR`, with written answers and no model, on 2026-12-28 with 0.2.140 and the counted rules: `ALL OK`. Each miss costs exactly one point, and limits 1 to 5 let the last good number through and stop the next one on Sonnet; on Haiku limits 1 to 3 were tried. It passes once more on the machine of the sessions right before each part. **Whether the repair works, only sessions can show.**

## What this cannot show

Seven rules on one Monday are more than people give. Every rule here has a reason, and people often give none. Notes that exist already stay where they are. Opus, ask mode, Codex and Copilot are not in it.
