# Third round of item 7: a note is found by meaning

Written before the held-back set in `set/` was scored. Item 7 of `dev/IMPROVEMENTS.md`: "of 100 requests that share no word with the note they need, at least 70 bring it up, and wrong notes do not rise; no download, no service". 0.2.133 reached 69 and 77 (experiments 262, 265, 267).

## Question

Does the prompt hook find at least 70 of 100 such notes with the examples of each writer, on requests that are new to it, and bring up no more wrong notes than 0.2.134, when Claude writes twelve example requests for a note in place of eight, and a word counts more when several of them use it?

## Arms

- **r:** 0.2.134 (`ddf8f833`). Eight requests; each word kept once. Points of a word: `26.4 * log(T / d + .5) / sqrt(log(T + .5))`, T the topics that have words, d those that have this word. A word of more than half the topics is left out. 100 points within one note name its topic; from the 11th known word of a request on, 5 more for each. A topic's bare name, and two of its key words, need 60 of the 100 beside them.
- **s:** r with this change (`plugin.patch`). Twelve requests of the same kind and length; the words are kept once for each request that uses them.
  1. Points of a word: `16.7 * log(T / d + .5) ^ .6 / log(T + .5) ^ .2`, times `1 + .3 * log2(requests of this note that use it)`. The rarest words count less against the others than before, repeated ones more. With one or two topics T counts as 8.
  2. A word is left out only when more than four in five topics have it.
  3. A topic has the points of its best note and a quarter of what its other notes have.
  4. From the 13th known word on, 8 more points are needed for each.
  5. A topic's bare name and two of its key words need 55 of the 100.
- Notes with the words of 0.2.132 to 0.2.134 go on working under the new rule, each word times 1.15, and `si.sh related` lists them, so the notes check gives them twelve requests. A session that still runs an older version finds no example words in the new index, and a new one none in an old index, until the next session start or save writes it anew; a topic's name and its key words work on.

## Which requests were still missed, and what a repair of each kind brings

On the work set, both writers' examples and both writers' requests, 400 lookups. r finds 238.

| Kind | How many | found by the new rule with r's eight requests | by r's rule with twelve | by both |
|---|---|---|---|---|
| found by r | 238 | 209 | 191 | 208 |
| the right topic is ahead, with too few points | 99 | 23 | 33 | 50 |
| another topic is ahead | 47 | 5 | 16 | 18 |
| hardly any known word (under 40 points) | 16 | 0 | 4 | 4 |
| **all** | **400** | **237** | **244** | **280** |

Neither repair does it alone: twelve requests under r's rule bring more known words, but of those of the other topics as well. The rule with eight requests finds as many as r and names fewer wrong ones. The last kind stays: nothing in the examples resembles the request.

## Seen before the plan

- **Tried on the tuning set of the second round and on the work set, and left out** because it brought one point or less, or cost wrong notes: a list of 380 everyday words that count less, more word endings, the note's own words at half, a margin to the next topic, the length of a note's list, other roots. Sixteen short requests of 4 to 9 words found 76 and 69 on the work set under a rule of this kind, eight long and eight short ones 76 and 69, twelve long ones 78 and 75, with fewer wrong notes than either.
- **The numbers of the rule were chosen** on six files of examples at once: the two for the work set, and four for the tuning set of the second round, each made of two drafts. About 60 variants were compared, so the numbers below are fitted.
- **By the hook itself** on the work set (`dev/meaning/`, now the set of `dev/test_meaning.py`):

| Examples by | found, of 100 by Opus | found, of 100 by Sonnet | ordinary, of 200 | six in one, of 100 | wrong | same, of 60 |
|---|---|---|---|---|---|---|
| r, Opus | 62 | 46 | 8 | 31 | 5 | 53 |
| r, Sonnet | 65 | 64 | 10 | 30 | 5 | 54 |
| s, Opus | 76 | 54 | 5 | 27 | 1 | 53 |
| s, Sonnet | 79 | 71 | 7 | 23 | 4 | 55 |

  r's row is from the model of the hook in Python; the model of s gave the hook's own answer in 2,240 of 2,240 lookups.
- **On the four older files** s finds 84, 78, 82 and 79 percent. There ordinary requests that bring up a note are 80 with s and 70 with r, over the four files together, of 1,200. On the work set it is 12 and 18.
- **Few and many topics**, by the model, topics drawn at random from both sets, both writers' requests, new examples: 3 topics 50% found (r 52%), 5: 68 (49), 10: 67 (56), 20: 70 (61), 30: 70 (62), 45: 69 (61), 60: 70 (59). Ordinary requests with a wrong note: at most about one point more than r from 3 topics on (60 topics: 9 to 10% and 8.5%). Requests about topics nobody saved bring up a wrong note more often: 14% and 11% at 30 topics. With one or two topics r finds more (79 and 76%, s 57 and 53%), but names them for 11 and 22% of all requests about something else; s for 1 to 2%.
- **What it costs:** Claude writes about 660 letters of examples for a note, 460 before.
- **What is expected of the held-back set:** about 75, with a chance of about 4 either way for each writer.

- **The rehearsal** (TRIAL=1, seeds 8001 to 8003, run 51355102355, commit `05234216`) met every condition but 9 and 10: the lookup took 1.6 ms more on the Mac and 3.3 ms more on Windows, and saving a note 254 ms more on the Mac. The limits stayed; the script was changed: the index now says itself which topics have words for all their notes, and two places no longer cut long texts in a way that is slow in the old bash of a Mac. The points of a word beside a topic's name are now those of the note that counts it most, because the new index has no first note. On the work set that made 27 of 22 long requests with Opus's examples and 53 of 52 in `same`, and left every other count as it was (the table shows the new ones). The second rehearsal (seeds 8011 to 8013, run 51361545805, commit `fea23f92`) met all eleven, but saving on Windows took 195 ms more, with 200 allowed. The index is now made without `sort`, and the word list is read in one go: in three jobs with 20 saves each that made saving on Windows 126 to 201 ms quicker than with r (run 51365830786). A third rehearsal (seeds 8021 to 8023) is made on the commit that is counted; every count on the work set is as in the table. Rule, wording and conditions are otherwise the same. The held-back set had not been scored.

## Material

`set/`: 30 topics that are not in the work set, 120 notes, 100 requests by Opus and 100 by Sonnet that share no word with their note, 100 short and 100 longer ordinary requests, 60 that share words. Committed (`ca586062`) before any rule was chosen. `twelve-*` for s and `eight-*` for r were written by fresh agents of both models that saw the notes and the instruction only, after the wording was frozen (`c627ac45`; the eight are the wording of 0.2.134). The session that built s has read none of it and scored nothing on it; it knows the names of the topics, because it drew up the list of 60 that was split. `tune/`: r's eight requests for the work set.

## Counting

`probe.py <plugin of r> <plugin of s>` on Windows Server 2025, Ubuntu 26.04 and macOS 15 with three seeds: nine jobs, `run.yml`, in one run of the checks workflow with all its other jobs, on a checkout that has s's plugin. SEED puts the topics in another order, which decides ties only: the runs repeat one result and are not independent samples. No session is started. `judge.py <folder>` reads the logs of all jobs and applies the list below. First rehearsals with TRIAL=1 (seeds 8001 to 8003, then 8011 to 8013 and 8021 to 8023) on the work set, then once on the held-back set (seeds 8101 to 8103).

## What follows, fixed beforehand

**Released, and item 7 closed,** if all of these hold in every run, s against r. "Together" is the sum over the examples of both writers. Limits on time hold for the median of the three seeds of a system.

1. **found is at least 70 of 100 with each writer's examples** (requests by Opus, as in the experiments before).
2. **Ordinary requests that bring up a note,** 200 single ones, are together not more than with r.
3. **Long requests,** six ordinary ones in one, 100 of them, are together not more than with r.
4. `wrong`, every wrong topic over the requests with words, those without and the short ordinary ones, is together not more than with r.
5. `same`, 60 requests that share words with their note, is together at most 3 of 120 lower.
6. `found, second writer` is not lower than with r, with each writer's examples.
7. With the eight requests that r kept, s finds together at most 8 of 400 fewer than r and brings up at most 4 of 400 ordinary ones more: notes from before the update are not worse off.
8. Without examples everything counted is the same as with r.
9. An ordinary request takes at most 1 ms more than with r (3 on Windows), and no text that names no topic gets longer.
10. The long request of 40,000 letters takes at most 0.1 s more; saving a note beside 120 others at most 60 ms more (200 on Windows).
11. Every script check passes on all systems, and no part of the script is longer than 600 lines.

If 1 fails, item 7 stays open or is closed as not reachable, and that is the takeover's decision; if anything else fails, s is not released from this run.

## Not covered

- No session with a real model: whether Claude writes twelve requests this good while it is busy with the user's work, and how often it leaves them out. That needs the owner's yes.
- No request by a person. All of the material is made up by two models.
- Notes in other languages than English.

## Result of the one count of the held-back set (added afterwards, 2026-12-23)

Run 51371920217, commit `b929eb45`, seeds 8101 to 8103, the same counts in all nine jobs. **Conditions 4 and 11 failed, so by the rule above s is not released from this run.** Nothing above this heading was changed after the count, and the set was not scored again. It is used up now: a second count of it gives the same numbers and proves nothing new.

| | r, Opus | s, Opus | r, Sonnet | s, Sonnet | together |
|---|---|---|---|---|---|
| 1. found, of 100 | 69 | **76** | 68 | **72** | 137 -> 148 |
| 2. ordinary, of 200 | 17 | 9 | 13 | 9 | 30 -> 18 |
| 3. six in one, of 100 | 25 | 15 | 19 | 12 | 44 -> 27 |
| **4. wrong (failed)** | 8 | 6 | 5 | 8 | **13 -> 14** |
| 5. same, of 60 | 53 | 52 | 49 | 53 | 102 -> 105 |
| 6. found, second writer, of 100 | 50 | 50 | 55 | 68 | 105 -> 118 |
| 7. s with r's eight: found of 200, ordinary of 200 | 119, 17 | 143, 20 | 123, 13 | 141, 10 | 242 -> 284, 30 -> 30 |

8, 9 and 10 held: at most 0.9 ms more for a request, saving 58 ms more on Windows, 3 and 117 ms less on Ubuntu and macOS.

- **Condition 4** failed by one. Its two parts went opposite ways: short ordinary requests with a note fell from 9 to 4, and a wrong topic beside or in place of the needed one, in the 200 lookups of condition 1, rose from 4 to 9. Whether that rise is chance, the run does not say; on the work set it stayed at 2.
- **Condition 11** failed in one of 47 jobs, `windows (check)`: "a remote that never answers: the start takes no longer than without (3.42 s, 1.04 s)" in `dev/test_team.py`, a limit on time in the team notes. The same job passed on the same commit in the rehearsal before (run 51367578286). This change does not touch that code; the cause was not looked for.
- **Condition 1** held, but Sonnet's 72 is two above the limit, less than the chance of about 4 either way.
- **Twelve requests are not clearly better than eight under the new rule.** Here eight found more (284 against 266 of 400) and named more notes for ordinary requests (30 against 18 of 400); on the work set twelve found more (280 against 246) with 12 against 14. Both sets together: 546 and 530 of 800 found, 30 and 44 of 800 ordinary ones.

## The second count, fixed before its set was written (2026-12-23)

A fresh set was asked for after the first count was reported. The question, both arms, the eleven conditions and `judge.py`'s limits stay as they are above; the plugin is the one that was counted first (`b929eb45`), not a line changed. Nothing in the first set was looked at to change anything.

- **Set:** `set2/`, made by the same briefs, by fresh agents of the same two models: 30 topics that no set before it used, 120 notes, and as many requests of each kind as in the first. The session sees the names of the topics and what a script says about the shape, not the texts.
- **Run:** once, `run.yml` with SET_DIR=set2, seeds 8201 to 8203, with all other jobs of the checks. If a job breaks before it has printed its counts, that job is started again; a job with counts is not.
- **What follows:** if all eleven conditions hold, s can be released and item 7 closed. A failure of condition 11 in a check that has nothing to do with this change is named, that job alone is started again once, and both results are reported; whether that is enough is the takeover's decision. If any other condition fails, s is not released, and this session advises to close the item as not reachable with a script: no third set.
- **Both counts are reported,** whatever comes out. Two tries make it easier for one of them to pass by chance, so the sum of both sets is given as well.

## Result of the second count (added afterwards, 2026-12-23)

Run 51383633111, plugin `b929eb45`, set `set2/` (`10517535`), seeds 8201 to 8203, the same counts in all nine jobs, all 58 jobs passed. **Conditions 1 and 6 failed: s is not released.** Both sets are used up. As fixed above, there is no third set for s, and the advice of this session is to close the item as not reachable this way.

| | r, Opus | s, Opus | r, Sonnet | s, Sonnet | together |
|---|---|---|---|---|---|
| **1. found, of 100 (failed)** | 73 | 72 | 67 | **63** | 140 -> 135 |
| 2. ordinary, of 200 | 7 | 5 | 9 | 3 | 16 -> 8 |
| 3. six in one, of 100 | 19 | 12 | 21 | 13 | 40 -> 25 |
| 4. wrong | 2 | 0 | 7 | 3 | 9 -> 3 |
| 5. same, of 60 | 49 | 50 | 46 | 45 | 95 -> 95 |
| **6. found, second writer, of 100 (failed)** | 55 | 49 | 64 | 55 | 119 -> 104 |
| 7. s with r's eight: found of 200, ordinary of 200 | 128, 7 | 139, 8 | 131, 9 | 139, 8 | 259 -> 278, 16 -> 16 |

8 to 11 held.

**Both held-back sets together,** examples and requests of both writers:

| | r | s | the new rule with r's eight requests |
|---|---|---|---|
| found, requests by Opus, of 400 | 277 | 283 | 312 |
| found, requests by Sonnet, of 400 | 224 | 222 | 250 |
| ordinary requests with a note, of 800 | 46 | 26 | 46 |
| six in one, of 400 | 84 | 52 | 67 |
| wrong | 22 | 17 | 21 |
| same, of 240 | 197 | 200 | 203 |

- **What s really does** is name fewer notes that are not needed; it does not find more. The gain of 14 and 13 on the work set was fitted: on new requests 6 of 400 are left, and none on requests by the second writer.
- **The arm of condition 7 did better than both.** The new rule with the eight requests that notes already have found 83, 76, 81 and 72 of 100, against 69, 68, 73 and 67 with r, with as many needless notes. That was seen after the counts, in an arm that was there to protect older notes, so it is a lead and no result: it was picked because it looked good. It would not have passed everywhere either. On the first set its `wrong` is 15 against 13 (condition 4), and on the work set it finds 68 with Sonnet's examples (condition 1).
- Why twelve requests do worse than eight on new material was not looked for.
