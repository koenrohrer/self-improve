# Experiment 377: a note says what to do, not only why

**Plan of 2026-12-29. No session has run. The rules, scripts and judge are written after the owner's yes and stand on `main` before the first session.** It asks for up to 40 runs: 24 on Sonnet, then 16 on Haiku only if Sonnet passes. A run is two conversations. By 374 (75,700 tokens a run) and with one more message, that is about 2 million tokens, and 1.3 million more.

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
- **All rules are new**, said as requests for the file at hand, as in 374. A fresh agent that has not seen the change writes them. Two others say for each how far it reaches; what they dispute is replaced. The author does not read them before the count. If they are still in dispute after three readings, the plan goes back to the owner.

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
- Reported beside it, without a limit: notes that say what to do, sorted by two agents that see neither arm nor outcome. That shows whether the change does what it is meant to.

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

The patch applies to 0.2.142. Nothing else has been tried.
