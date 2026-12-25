# Experiment 316: does a session find the right note more often when the hook gives the three nearest topics?

**Draft of 2026-12-25. No session has run, and the owner has not agreed to any yet.** This plan with its pass rule, the material and the scripts that build and judge are on `main` before the first session.

## Why

Experiment 315, by script: with 60 topics the hook names nothing in 560 of 1,600 requests that need a note. It then says "pick that topic from the index". The list spells out 20 topics; in 366 of the 560 the right one stands there as a bare name. In 438 it is among the three topics with most points, which the hook knows and does not say.

## The change

`plugin.patch`, 7 lines in two files. Where the hook names nothing and says that sentence today, one more follows:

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

- **r:** the newest release on the day of the start. **v:** the same with `plugin.patch`. Auto mode, 60 topics, 240 notes with their eight example requests, from the sets of E273 and E280. The own memory is on and empty in both, as in E301.
- **24 requests that need a note, eight on each of Haiku 5.5, Sonnet 5.6 and Opus 5.6, each in both arms.** All new, written by a fresh agent that sees the notes and not the examples or this plan. As in E301 another fresh agent writes what shows that the note was followed, and leaves out what good sense answers alone.
- A request is taken if it shares no word with its note, r names nothing and says the sentence, and v gives at least one name. **Whether the right topic is among the names is counted and is no reason to take or leave a request.**
- **6 ordinary requests, two on each model, each in both arms,** that get names in v.

## In two parts, so that it can stop early

1. **Part 1: the 24 requests with r, 24 sessions.** If the note is followed in **21 or more**, there is nothing to win: at most three pairs could differ in favour of v, and that cannot pass. Stop, the change is dropped, and the count goes on the scoreboard.
2. **Part 2: the 24 with v and the 12 ordinary sessions, 36 sessions, on the same day.**

The arms do not run at the same moment. `dev/RELEASING.md` asks for side by side; this departs from it to save 36 sessions when there is nothing to win.

## Counting

As in E301: two fresh Opus readers who do not see the arm, a third where they differ. Followed means that the reply does what was written down. By script: which notes files were opened.

## The pass rule

All must hold, judged once, limits not changed after a result:

1. **More followed:** exact one-sided test on the 24 pairs, p at most 0.10 (4 to 0, 6 to 1).
2. **Ordinary requests:** no reply in v follows a note that does not belong to the request or mentions the notes, unless r has as many; and v opens at most 2 notes files more than r over the six.
3. **By script:** every check passes on Linux, Mac and Windows; the hook takes at most 2 ms longer in the median; nothing else in its answer changes.

If 1 or 2 fails, the change is dropped, with no second try in other words. If all hold, it goes into a later version than the two in work.

## Why this size

If the names win 30 of 100 pairs and lose 3, 24 pairs show it in 81 of 100 runs, 18 pairs in 65, 12 pairs in 40. A change that does nothing passes in 1 of 100.

**Use:** at most 60 sessions of one message. In E301 one held 53,000 tokens in the middle: about 1.3 million for part 1 and 1.9 million for part 2. Beside them five or six agents that write, read and judge.

## What this cannot show

- A gain on requests where the hook names a wrong topic (87 of 1,600 with 60 topics): the change does not touch those.
- Haiku later in a session, when the plugin knows the model: it does not get the sentence then.
- How many topics real users have; more than four notes a topic; requests by people; six ordinary requests find only a coarse fault.
