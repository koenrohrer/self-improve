# Experiment 272: a note is found by meaning, with twelve example requests and a new weighing

**Counted:** r is `ddf8f833` (0.2.134), v, called s below, is `b929eb45`. Paths under `dev/drafts/meaning-4/` are paths of the draft; `set/` and `tune/` lie here in `E272-set/`, and what changes in `E272-variant.patch`.

**Where the plan was.** It was not on `main` before the run, as step 5 of `dev/RELEASING.md` asks. It was pushed on the public side branch `side/meaning-4` (`dev/drafts/meaning-4/plan.md`) at 14:23 UTC on 2026-12-23; its last change, about the rehearsals, at 15:21 UTC with the plugin that was counted. The run began at 15:41 UTC. It came to `main` only with this record, after the result was known. The text from here to "Result" is the plan as it stood at the run, unchanged.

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

## Result

Counted once on 2026-12-23 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51371920217), 58 jobs), the same counts in all nine jobs. `judge.py` says:

```
r ddf8f833 v b929eb45c9044e991ede638ecd540d21fa2af954 seeds 8101 8102 8103
condition 1: yes, opus 69 -> 76, sonnet 68 -> 72 of 100
condition 2: yes, opus 17 -> 9, sonnet 13 -> 9 of 200, together 30 -> 18, without words 19
condition 3: yes, opus 25 -> 15, sonnet 19 -> 12 of 100, together 44 -> 27
condition 4: NO, opus 8 -> 6, sonnet 5 -> 8, together 13 -> 14
condition 5: yes, opus 53 -> 52, sonnet 49 -> 53 of 60, together 102 -> 105
condition 6: yes, opus 50 -> 50, sonnet 55 -> 68 of 100
condition 7: yes, found of 200: opus 119 -> 143, sonnet 123 -> 141; ordinary of 200: opus 17 -> 20, sonnet 13 -> 10
condition 8: yes, r [0, 0, 41, 11, 8], s [0, 0, 41, 11, 8]
condition 9: yes, ms more without words, opus, sonnet: {'windows-2025': [0.0, 0.4, 0.9], 'ubuntu-26.04': [0.1, 0.2, 0.3], 'macos-15': [0.1, 0.5, 0.6]}, longer texts 0
condition 10: yes, s more for 40,000 letters, first and later: {'windows-2025': [-0.01, -0.01], 'ubuntu-26.04': [-0.01, -0.01], 'macos-15': [-0.02, -0.02]}; ms more to save a note: {'windows-2025': 58, 'ubuntu-26.04': -3, 'macos-15': -117}
condition 11: NO, 46 of 47 jobs passed: windows (check) failed; they ran on v's plugin: yes; longest part 591 lines
the held-back set
FAILED: 4, 11
```

**Not released: conditions 4 and 11 failed.**

- **Condition 4** failed by one: 13 wrong notes with r, 14 with s. Short ordinary requests with a note fell from 9 to 4; a wrong topic beside or in place of the needed one, in the 200 lookups of condition 1, rose from 4 to 9. Whether that rise is chance, the run does not say.
- **Condition 11** failed in one of 47 jobs, `windows (check)`: "a remote that never answers: the start takes no longer than without (3.42 s, 1.04 s)", a limit on time in `dev/test_team.py`. This change does not touch that code. A separate lab run afterwards, on the code of `main` without this change ([run](https://github.com/koenrohrer/self-improve/actions/runs/51396951665), twelve Windows machines), points to a busy machine: with every core kept busy, 34 of 253 starts beside a server that never answers took more than 2.5 s longer than the median start without one; on idle machines 0 of 598. Whether the machine of the counted run was busy was not measured. The condition stays failed.
- **Condition 1** held, but Sonnet's 72 is two above the limit, less than the chance of about 4 either way that the plan names.
- **An arm that was not the candidate did better.** The new weighing with the eight requests that notes already have found 284 of 400 (both writers' examples and requests), s 266, r 242. It was there to protect older notes, so this is a lead and no result.

The set is used up. A second count on a fresh set, with the plugin unchanged, is [273](E273-twelve-example-requests-second.md).
