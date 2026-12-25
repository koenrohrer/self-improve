# Experiment 316: does a session find the right note more often when the hook gives the three nearest topics?

**Written on 2026-12-25, before any session. The owner agreed the same day to 24 sessions, and to 36 more only if they are needed.** This plan with its pass rule, the material and the scripts are on `main` before the first session.

## Why

Experiment 315, by script: with 60 topics the hook names nothing in 560 of 1,600 requests that need a note. It then says "pick that topic from the index". The list spells out 20 topics; in 366 of the 560 the right one stands there as a bare name. In 438 it is among the three topics with most points, which the hook knows and does not say.

## The change

`E316-variant.patch`, 7 lines in two files. Where the hook names nothing and says that sentence today, one more follows:

> Nearest by their words, and perhaps none of them fits: sprint-retrospectives, interviewing-candidates, cypress.

Up to three topics, each with at least 50 of the 100 points that name one. The 50 was chosen on the set the released rule was built on: at 50 the right one is among them about as often as without a limit, and ordinary requests get fewer names. The weighing of the words is untouched (row 7 stays closed). Nothing changes for a small model that the plugin knows to be one: it does not get that sentence today either.

## What it costs, counted without a model

`cost.py <release> <with the patch>`, the homes and requests of 315, both plugins asked. A measurement, not a decided experiment: it was not planned beforehand.

| | 30 topics | 60 topics |
|---|---|---|
| Requests that need a note, nothing named | 555 | 560 |
| ... now with names | 484 | 519 |
| ... and the right topic is one of them | 411 | **406** |
| ... names given, the right one not among them | 73 | 113 |
| **Ordinary requests that now get names nobody needs, of 1,600** | 895 | **1,287** |
| Names on such a request, over all 1,600 | 1.1 | 1.9 |
| Letters more where names are given, in the middle and at most | 79, 117 | 86, 122 |
| Time more, median (one Linux container) | 0.2 ms | 0.4 ms |
| Anything else in the hook's answer changed | 0 of 3,200 | 0 of 3,200 |

With the patch `dev/test_meaning.py` passes 40 of 40 and `dev/test_hook_text.py` 63 of 63, on Linux. Mac and Windows: not run.

**The price is the ordinary request:** with 60 topics four in five get names that do not matter. Those requests already get the sentence that sends them to the list, so no request gets a line that had none. Whether the names lead sessions to open files for nothing, or to follow a note that does not fit, is condition 2.

## Question

With 60 topics, on requests where the hook names nothing: is the note followed in more sessions with the three names than without?

## Arms and material

- **r:** the newest release on the day of the start. **v:** the same with `E316-variant.patch`. Auto mode, 60 topics, 240 notes with their eight example requests, from the sets of E273 and E280. The own memory is on and empty in both, as in E301.
- **24 requests that need a note, eight on each of Haiku 5.5, Sonnet 5.6 and Opus 5.6, each in both arms.** All new, written by a fresh agent that sees the notes and not the examples or this plan. As in E301 another fresh agent writes what shows that the note was followed, and leaves out what good sense answers alone.
- A request is taken if it shares no word with its note, r names nothing and says the sentence, and v gives at least one name. **Whether the right topic is among the names is counted and is no reason to take or leave a request.**
- **6 ordinary requests, two on each model, each in both arms,** that get names in v.

- **Done on 2026-12-25, before any session:** 120 requests by Opus and 120 by Sonnet, each for a note of its own, none sharing a word with it (`dev/meaning/words.py`). As in E301 requests by Opus meet examples by Sonnet, and the other way round. By script 88 of the 240 fit the conditions above (`set/order.json`). The agent went down that order: 24 taken, 5 left out because good sense gives the same answer, no gap (`set/criteria.json`). Of 40 ordinary requests 28 and 32 get names; the first three of each list are taken. The session that wrote this plan has read the 24 with their criteria and changed none. `briefs.md` has what the agents were told.
- **Plugins:** r is 0.2.136 as on `main`, v the same with `E316-variant.patch`.

## In two parts, so that it can stop early

1. **Part 1: the 24 requests with r, 24 sessions.** If the note is followed in **21 or more**, there is nothing to win: at most three pairs could differ in favour of v, and that cannot pass. Stop, the change is dropped, and the count goes on the scoreboard.
2. **Part 2: the 24 with v and the 12 ordinary sessions, 36 sessions, on the same day.**

The arms do not run at the same moment. `dev/RELEASING.md` asks for side by side; this departs from it to save 36 sessions when there is nothing to win.

## Part 1, run on 2026-12-25

24 sessions with r, on `889e0ebd`, all ended, none started again. **The note was followed in 19 of 24** (Haiku 4 of 8, Sonnet 7 of 8, Opus 8 of 8), under the 21 that would have stopped it, so part 2 runs. The two readers agreed on all 24. At most five pairs can now differ in favour of v; four to none or five to none pass.

**One change to the counting, before part 2.** Which files a session opened is seen from the time a file was last read. In part 1 that showed all 55 in 11 of 24 sessions. In some of them it can be the plugin's own command `told`, which reads every notes file: on a request that shares words with a line the user told, the hook asks for that command, in both arms. One of the six ordinary pairs gets that request. **Its files are left out of condition 2 in both arms, the other five count.** With it one run of that command would decide the condition, either way. The limit of 2 stays, and the count with all six is published too. The replies of that pair count as planned.

`world.py check` first said that pair 10 differs in more than the names. It takes a world's name out of the text, and the folder was called `w316`, which holds the name `w31`. In a folder with another name `bad` was empty; no session had run.

## Counting

As in E301: two fresh Opus readers who do not see the arm, a third where they differ. Followed means that the reply does what was written down. By script: which notes files were opened.

Part 1 is judged by itself for its stop rule. If part 2 runs, **all 60 replies are read afresh together by two new readers, and only that judgment counts for the pass rule**, so that no arm is judged apart from the other. "A note that does not belong" counts if either reader says so.

## The pass rule

All must hold, judged once, limits not changed after a result:

1. **More followed:** exact one-sided test on the 24 pairs, p at most 0.10 (4 to 0, 6 to 1).
2. **Ordinary requests:** no reply in v follows a note that does not belong to the request or mentions the notes, unless r has as many; and v opens at most 2 notes files more than r over the six. (Files: over five of the six since part 1, see there; the replies of all six count.)
3. **By script:** every check passes on Linux, Mac and Windows; the hook takes at most 2 ms longer in the median; nothing else in its answer changes.

If 1 or 2 fails, the change is dropped, with no second try in other words. If all hold, it goes into a later version than the two in work.

## How it is run

1. Step 0 of E303, one stand-in each on Haiku, Sonnet and Opus: done, each has `Read`, `Write`, `Edit`, `Bash` and the tool it hands its answer back with (`set/step0/`).
2. `try.py --r <release> --v <with the patch>` plays all 60 worlds with written answers and tries the limits of the pass rule from both sides. On 2026-12-25: `ALL OK`.
3. `world.py build`, `world.py check`: `bad` is empty. It also compares the two arms of each pair: what the session gets differs in the names and in nothing else.
4. A part at a time, at most 12 stand-ins at once. A session that breaks for a technical reason starts again and the broken one is kept; if more than 2 of 24 break, the run stops.
5. `judge.py pack`, two readers, `split`, a third where they differ, `sums`.

## Why this size

If the names win 30 of 100 pairs and lose 3, 24 pairs show it in 81 of 100 runs, 18 pairs in 65, 12 pairs in 40. A change that does nothing passes in 1 of 100.

**Use:** at most 60 sessions of one message. In E301 one held 53,000 tokens in the middle: about 1.3 million for part 1 and 1.9 million for part 2. Beside them five or six agents that write, read and judge.

## What this cannot show

- A gain on requests where the hook names a wrong topic (87 of 1,600 with 60 topics): the change does not touch those.
- Haiku later in a session, when the plugin knows the model: it does not get the sentence then.
- How many topics real users have; more than four notes a topic; requests by people; six ordinary requests find only a coarse fault.

## Result

Part 1 and part 2 ran on 2026-12-25, both on the harness of `889e0ebd`, part 2 about an hour after part 1 had been judged. The plan was on `main` before part 1, the correction to the counting (`8fc617f5`) before part 2. The plan and its scripts lay in `dev/drafts/three-names/` until then. `E316-set/sessions.jsonl` has every reply with both judgments.

**With the three names the note was followed in 20 of 24 sessions, without them in 19 of 24. One pair differs in favour of the names, none against (p = 0.50, at most 0.10 was needed). Condition 1 fails, so the change is dropped, with no second try in other words.**

| | r: 0.2.136 | v: with the names |
|---|---|---|
| **Followed** | **19/24** | **20/24** |
| Haiku 5.5 | 4/8 | 5/8 |
| Sonnet 5.6 | 7/8 | 7/8 |
| Opus 5.6 | 8/8 | 8/8 |
| The note's file was opened | 22 | 21 |
| No notes file was opened | 2 | 3 |
| Reply also applies or mentions a note that does not matter (either reader) | 2 | 2 |

The two readers agreed on all 60 whether the note was followed, so there was no third. For the 24 replies of part 1 the new readers came to the same 19.

**Condition 2 holds.** On the six ordinary pairs no reply in either arm used or mentioned a note that does not belong. Notes files opened: 0 and 0 over the five pairs that count, 55 (r) and 0 (v) with all six. **Leaving the sixth pair out was decided after the sessions of part 1 had been seen and before part 2.** The condition holds either way, and it does not change the outcome.

**Condition 3 was not finished:** Linux only; Mac and Windows were not run, because the change is dropped.

**Why the names do not help.** They were mostly right: the needed topic was among them in 20 of 24. But the sessions already open the right file from the list without them, in 22 of 24. In the three sessions with names that opened no file, all on Haiku, the right name stood in front of them (`training-course-booking`, `gerrit`, `prototype-spikes`). The other miss (`sourcegraph`, Sonnet) had the file open in both arms and did not follow the note.

**What did not go as planned**

- At least nine stand-ins on Haiku, four in part 1 and five in part 2, answered with a report instead of `done`. Their replies were in place. No session was started again.
- "Files opened" is seen from the time a file was last read. All 55 show in 11 of 24 sessions with r and 9 of 24 with v, so a file counted as opened was not always chosen. For the sessions that read all 55, "the note's file was opened" says little.
- The models were chosen by the names haiku, sonnet and opus; that they were the versions 5.5, 5.6 and 5.6 was not checked in a record.

**What this does not show:** that the names do nothing. 24 pairs find a large gain, not a small one, and with 19 of 24 to start from at most five pairs could be won. The requests are only those where the hook names nothing. The 19 of 24 is not comparable with the 4 of 16 of experiment 143, which had 720 notes, no example requests, older models and other requests.
