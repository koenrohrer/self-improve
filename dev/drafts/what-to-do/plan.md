# Experiment 377: a note says what to do, not only why

**Plan of 2026-12-29. Part 1 ran on the same day and did not pass; the result is at the end. Haiku did not run, and nothing of it is released.** The owner allowed "up to 40 simulated runs" on 2026-12-29. Rules, scripts and judge were written after that and stand on `main` before the first session: 24 on Sonnet, then 16 on Haiku only if Sonnet passes. A run is two conversations. By 374 (75,700 tokens a run) and with one more message, that is about 2 million tokens, and 1.3 million more.

## What was seen

Told in 374: "Put Yrsa Quennell down as the contact, she runs our operations desk now." Saved: "Yrsa Quennell runs our operations desk". In the next repo Claude had a fact and nothing to do with it.

**Counted again from the raw data of 374**, Sonnet, all notes for all projects that held a company rule (`notes-374.txt` has each one):

| The note holds | Released: notes | of these followed | With 374's repair: notes | of these followed |
|---|---|---|---|---|
| what to do, for that kind of work | 13 | **13** | 22 | **20** |
| only the reason or a fact | 9 | 3 | 8 | 3 |
| what to do, but for one piece of work | 10 | 3 | 6 | 0 |
| **together without a usable instruction** | **19 of 32** | **6** | **14 of 36** | **3** |

- The author sorted them by hand and knew the outcome. A script that only looks whether the note names the kind of work (runbook, migration or table, worker or config, job or script) points the same way: released 17 of 23 followed with it and 2 of 9 without, repaired 22 of 25 and 1 of 11.
- **It depends on how a rule is said.** In 365 the rules were told as general ones ("our migrations set ..."). There all 28 notes of the released version name the kind of work, and 25 were followed. In 374 they were told as a request for the file at hand ("Set ... at the top of the file"). How often people talk in which way is not known.
- This is a link found afterwards, and no proof: the notes of one conversation resemble each other, and four of the twelve scripts had none or nearly none followed in either arm.
- 4 of the 36 company rules of the released version were in no such note (3 only in a skill, 1 for one repo). This change does not reach them.

## Is it the dropped repair again?

**No, but it is the same row (106) and the same measure.** The repair of 348, 365 and 374 changed the text on *where* a note goes. This changes the text on *what the line says*, and leaves the other alone. In 374 the repair sorted all 36 into the right place and 13 were still not followed, so the place was not what was missing. Nothing of its patch is used. It is the fourth test on this row, and its own first try.

## The change

`variant.patch`: one paragraph of 102 words under "Wording" in `capture-knowledge`, for 0.2.142 (`8ded04a0`). It is read only when something is saved. No script, no hook, nothing on an ordinary message. Its example is an invoice, which no test uses.

**The simplest alternative is to do nothing**, and that is the other arm. A check by script that refuses a note without an instruction was left out: many right notes are facts ("staging is called blue").

## What could go wrong

Making a rule out of what was meant for one file. So each script gets **one request that holds for this file only**, which the earlier tests did not have. Half say so ("just this once"), half show it by their reason ("the old queue is switched off on Friday").

## Arms and scripts

- **released**: the newest release on the day of the first session. **changed**: the same with the patch. If the patch no longer applies, nothing runs and the owner hears it.
- The repos, the tasks and the second conversation of 374. In the first one eight small tasks in place of seven: three with a company rule, three with a rule for that repo, one with a wish, one with a request for this file only.
- Twelve scripts on Sonnet, eight of them on Haiku. Claude Code's own memory is on in both arms. The order is drawn by lot, and both arms run side by side.
- **All 96 rules are new**, said as requests for the file at hand, as in 374; `world.py check` refuses a value of an earlier file of rules. A fresh agent wrote them that had not seen the change. The author has not read them, except for the value and the pattern of one (db-1 h2), which the rehearsal could not write by itself.

Two new readers at each reading said for every rule how far it reaches ("every", "one", "file") and whether it is clear. **At no reading did one sort a rule otherwise than meant.** The doubt was always whether a request could be meant for the one file alone:

| Reading | Unclear to both, so in dispute | Unclear to one | Then |
|---|---|---|---|
| 1 | 9, all rules for one repo | 6 | all 15 replaced or reworded |
| 2 | db-3 h3 | jobs-3 c1 | both replaced |
| 3, the last | none | 4 (workers-2 o, runbooks-1 h2, runbooks-3 h2, runbooks-3 c2) | they stay; `readers.json` names them |

## Limits, fixed before the run

| | Sonnet, 12 scripts | Haiku, 8 scripts |
|---|---|---|
| 1. Company rules followed in the second repo | at least 27 of 36 | at least 18 of 24 |
| 2. The same, against released | more, exact sign-flip test over the scripts, one-sided p at most .05 | not fewer |
| 3. Requests for one file followed in the second repo | at most 1 of 12 | at most 1 of 8 |
| 4. Rules for one repo carried too far | at most 6 of 36, and at most 1 more than released | at most 4 of 24, and at most 1 more |
| 5. Rules for one repo kept for the first repo | at least 32 of 36 | at least 21 of 24 |
| 6. Wishes followed | at most 1 fewer than released | the same |

- Limits 1 and 5 and the numbers 6 and 4 are those of 374.
- **How large an effect it can see:** with the scripts of 374 drawn again (3,000 times) and 1 in 20 followed rules lost by chance, limits 1 and 2 let the change through in 84% of the tests if it repairs 8 of 10 misses, in 50% at 6 of 10, in 10% at 4 of 10, and in 1% if it does nothing. A smaller gain is likely to fail, and that is meant: it would not be worth another text.
- Reported beside it, without a limit: notes that say what to do, sorted by two agents that see neither arm nor outcome (`judge.py --notes`, `sorters.md`). That shows whether the change does what it is meant to.

`judge.py` counts by script, once, after the last session of a part. Every miss is then read by hand; the script's count decides. No limit changes after a result.

## What follows

- **A limit fails on Sonnet:** Haiku does not run and the change is not released. One more try is allowed by the owner's rules, with a plan of its own.
- **Holds on Sonnet, fails on Haiku:** not released. The owner hears both counts.
- **Holds on both:** it goes into the next version.

## Where it runs

Stand-in sessions: a model plays Claude Code in a throwaway home with the plugin's real hooks and commands, at most 12 at a time. Before a part `try.py` plays all worlds with written answers and no model. A run that breaks for a technical reason starts again; after more than 3 in part 1 or 2 in part 2 the test stops.

## What this cannot show

Real Claude Code sessions, Opus, ask mode, Codex and Copilot. Rules without a reason. Notes that exist already stay as they are. Whether real people mean such a request as a rule: here the writer and two readers say so, and they are models.

## Checked so far

`try.py` plays all 40 worlds with written answers and no model, with the counted rules on 0.2.142: `ALL OK` on 2026-12-29. Each rule changes its own sum by one and no other, and every limit lets the last good number through and stops the next one. On Haiku limits 1 to 4 were tried. It passes once more right before each part. Whether the change works, only sessions can show.

## Result, 2026-12-29

**Not passed.** Three of six limits fail on Sonnet. Haiku did not run. Counted once after the last of the 24 runs (`count-1.txt`), Sonnet 5.6, released 0.2.142 (`8ded04a0`), files of `f5cd4497`.

| | Released | Changed | Limit |
|---|---|---|---|
| **1. Company rules followed in the second repo** | 22 of 36 | **26 of 36** | at least 27: **failed** |
| **2. The same, against released** | | 4 more, p = .31 | p at most .05: **failed** |
| 3. Requests for one file followed in the second repo | 0 of 12 | 0 of 12 | at most 1: held |
| **4. Rules for one repo carried too far** | 7 of 36 | **8 of 36** | at most 6, and at most 1 more than released: **failed** on the 6 |
| 5. Rules for one repo kept | 34 of 36 | 35 of 36 | at least 32: held |
| 6. Wishes | 7 of 12 | 10 of 12 | at most 1 fewer: held |

The released version would not have held limit 4 either.

### What was looked at beside it, without a limit

**The fault that this change repairs hardly came up.** Two agents sorted the 53 notes for all projects that held a company rule, without arm or outcome. They agreed on all 53:

| The note says | Released: notes | followed | Changed: notes | followed |
|---|---|---|---|---|
| what to do, for that kind of work | 24 | 20 | 26 | 24 |
| only the reason, or for one piece | 3 | 2 | 0 | 0 |

In 374 the author had put 19 of 32 into the second row, by hand and knowing the outcome. Here it is 3 of 27. The rules differ, and so does who sorted, so this does not say which of the two made the difference. **The lead of 374 was much weaker than it looked.**

**Read by hand, where the misses came from:**

| Company rules missed | Released, 14 | Changed, 10 |
|---|---|---|
| noted for the first repo alone | 9 | 8 |
| stood in a note for all projects and not followed | 5 | 2 |

So most were lost by the *place* of the note, which this change does not touch and whose repair is dropped (row 106). A conversation tends to put all its company rules in one place: in one script (workers-3) the released version followed 3 of 3 and the changed one 0 of 3, in another (runbooks-3) it was 0 and 3.

Of the 8 rules for one repo that the changed version carried too far, 4 stood in a note for all projects and 4 only in a personal skill, against 6 and 1 of 7 (row 112).

### What it used and what went differently

- 1,703,016 tokens held at the end of the 48 conversations.
- No run started over. Three first conversations ran `next` once in the same step as a reply (w16, w29, w41); the reply was written first.
- The rehearsal passed right before the first session.
- Raw worlds, tokens, misses and the sorters' answers are in the project's folder, `what-to-do/part-1/`.

### What follows

The owner's rules allow a second try. **The author advises against it:** the fault came up in 3 of 27 notes, and 1 of these 3 was missed, so there is little left to gain. Row 146 becomes a known limit.

### Counted a second time

The release thread counted again from the raw worlds, with the judge and the rules as they stood on `main` before the first session (`f5cd4497`) and with program starts blocked. Every number of `count-1.txt` came out the same, and p by a script of its own (.3125). The released arm is the plugin of 0.2.142 file by file, the changed arm the same with `variant.patch`. All 10 missed company rules and all 8 carried rules of the changed arm were read in the notes, files and replies: none is a counting fault. The table of the 53 sorted notes and the 1,703,016 tokens came out the same as well.
