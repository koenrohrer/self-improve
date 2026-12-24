# Experiment 280: a note is found by meaning, the last candidate: the new weighing with the eight requests that notes already have

**Counted:** once, with seeds 8301, 8302 and 8303. If any condition fails, t is not released and item 7 is closed for good. Experiments 274 to 280 are counted in one run, on one commit that holds all their changes (`e5c3b271`, with the jobs of the count on top); `dev/drafts/joint-274/` puts it together. So the condition on the jobs of the checks is judged on all of them together. If one experiment does not hold, its change is taken out and all release checks run again on what is left. Condition 11 below is read by this plan's own judge, from the 47 jobs it names; `page` and `docs` are not among them.

- **r is `c3a62280` and t is `e5c3b271`:** 0.2.134 with the changes of 274 to 279, without and with this one. That is "the state of the counted run without this change", which the plan below allows for r, and condition 11 asks for it: the checks have to run on t's plugin, to the byte. What changes is the same, line for line, as from `ddf8f833` to `1bb8a03d`. Of the other changes none touches the search for notes; both arms have them.
- **The plan below is the one of commit `c61186e8`, word for word.** Paths under `dev/drafts/meaning-5/` are paths of the draft; the same files lie here in `E280-set/`, and what changes in `E280-variant.patch`. `plugin.patch` there is the same change. `eMMM` in the names of jobs is `e280` in the run.
- **The judge was repaired before the count** (`E280-set/judge.py`; the probe and the job are as in the draft). Condition 11 lets a check that fails only on its own time limit start again once. The draft's judge looked for a time in the line of the failed check, but `test_si` writes what it measured on the line below. So the failure that stopped experiments 270 and 271, the notes page built in 1,140 ms, would have stayed a NO after a good second run. For `test_si` the judge now accepts that one check, with a second or more on the line below it and nothing else failed, and no other. It also no longer takes a check of `test_si` for one on time because its name holds a time ("within the hook's 5 seconds"). `windows (check)`, which runs `test_si` beside others, is read the same way; there a check of the others counts if its line gives a measured time. No condition was changed. Tried with made-up logs and with the real log of that failure (run 51388838543).
- **The clause on time limits** that the other plans of this run have as a section of its own stands in condition 11 here.
- **`set/` has not been scored** and was copied without being opened. No seed of the count has been used.

Written on 2026-12-23, before the third held-back set in `set/` was scored. Item 7 of `dev/IMPROVEMENTS.md`: "of 100 requests that share no word with the note they need, at least 70 bring it up, and wrong notes do not rise; no download, no service".

## Question

Does the prompt hook find at least 70 of 100 such notes with the examples of each writer, on requests that are new to it, and bring up no more wrong notes than 0.2.134, when only the weighing of the words is changed and Claude goes on writing eight example requests?

## Arms

- **r:** 0.2.134 (`ddf8f833`), or the state of the counted run without this change. Points of a word: `26.4 * log(T / d + .5) / sqrt(log(T + .5))`, T the topics that have words, d those that have this word. A word of more than half the topics is left out. 100 points within one note name its topic; from the 11th known word of a request on, 5 more for each. A topic's bare name, and two of its key words, need 60 of the 100 beside them.
- **t:** r with this change (`plugin.patch`, one file, `plugin/hooks/lib/related.sh`):
  1. Points of a word: `19.205 * log(T / d + .5) ^ .6 / log(T + .5) ^ .2`. The rarest words count less against the others than before. With one or two topics T counts as 8.
  2. A word is left out only when more than four in five topics have it.
  3. A topic has the points of its best note and a quarter of what its other notes have.
  4. From the 13th known word on, 8 more points are needed for each.
  5. A topic's bare name and two of its key words need 55 of the 100.
- What Claude is asked to write, what is kept beside a note, and the look of the index stay as in 0.2.134. Nothing has to be written anew for older notes. An index that 0.2.134 made is read by its numbers until the next session start or save makes a new one.

## How t was found

**After two counts, in an arm that was meant for something else, and picked because it looked good.** The candidate s (`b929eb45`: this weighing with twelve requests) failed both its counts. Its plan had an arm for older notes: s's weighing with r's eight requests. That arm did better than both. t is that arm made into a plugin of its own. No number was changed: 19.205 is s's 16.7 times the 1.15 that s gave to lines with each word once, and both give the same whole number for every T from 3 to 399. t and s with r's lines gave the same answer in 5,880 of 5,880 lookups, on the three earlier sets, with 30, 5, 2 and 1 topics.

The numbers of the weighing themselves were chosen on the work set and on the tuning set of the second round, about 60 variants compared. The first and second set below were held back when they were counted. No set was used to change t.

All earlier numbers, r -> t; the misses against the conditions below are in bold:

| | work set, Opus | work set, Sonnet | first set, Opus | first set, Sonnet | second set, Opus | second set, Sonnet |
|---|---|---|---|---|---|---|
| found, requests by Opus, of 100 | 62 -> 70 | 66 -> **68** | 69 -> 83 | 68 -> 76 | 73 -> 81 | 67 -> 72 |
| found, requests by Sonnet, of 100 | **46 -> 44** | 64 -> 64 | 50 -> 60 | 55 -> 65 | 55 -> 58 | 64 -> 67 |
| ordinary, of 200 | 8 -> 5 | 10 -> 9 | 17 -> 20 | 13 -> 10 | 7 -> 8 | 9 -> 8 |
| six in one, of 100 | 31 -> 28 | 30 -> 18 | 25 -> 20 | 19 -> 19 | 19 -> 20 | 21 -> 8 |
| wrong | 5 -> 5 | 5 -> 5 | 8 -> 7 | 5 -> 8 | 2 -> 1 | 7 -> 5 |
| same, of 60 | 53 -> 54 | 54 -> 54 | 53 -> 53 | 49 -> 52 | 49 -> 50 | 46 -> 48 |

- **On the work set t would fail** conditions 1 (68 with Sonnet's examples) and 6 (44 against 46).
- **On the first set t would fail** condition 4: `wrong` 15 against 13 together.
- **On the second set** all conditions on counts would hold.

So of three sets it passes one. What speaks for it is the sum of the two held-back ones: 312 of 400 found against 277, 250 of 400 against 224 with the second writer's requests, 46 and 46 of 800 ordinary ones, `wrong` 21 against 22. A lead that was picked for its good numbers usually does worse the next time.

### Homes with fewer topics: more found, and more brought up for nothing

Measured with the hook itself on 2026-12-23, after the third set was committed and without it: topics drawn at random from the first and second set, the examples of both writers. "Something else" is half ordinary requests and half requests about topics that this home has no notes on. No condition covers this, and nothing was changed because of it.

| Topics outside the session | found, r | found, t | named for something else, r | t |
|---|---|---|---|---|
| 1 | 73 of 158 | 83 | 4 of 1,920 | 6 |
| 2 | 56 of 160 | 62 | 4 of 960 | 7 |
| 3 | 133 of 244 | 118 | 11 of 960 | 6 |
| 5 | 424 of 802 | 546 | 28 of 1,920 | 62 |
| 10 | 345 of 544 | 377 | 24 of 640 | 36 |
| 20 | 333 of 528 | 373 | 18 of 320 | 24 |

With three topics t finds fewer. From five on it finds more, and more notes come up that nobody needs: 122 of 2,880 with t, 70 with r. The held-back set has 30 topics, and all of its requests for notes are about topics that are there, so the count does not show this. The plan of s gave other numbers for r with one or two topics (79 and 76 percent found, 11 and 22 percent named for something else). They came from a model in Python; the hook does not confirm them.

## Material

`set/`: 30 topics that no set before it used (213 names were ruled out), 120 notes, 100 requests by Opus and 100 by Sonnet that share no word with their note, 100 short and 100 longer ordinary requests, 60 that share words, and `eight-opus.json` and `eight-sonnet.json`: eight example requests for each note in the wording of 0.2.134. Made by the briefs of the two sets before, by ten fresh agents of the same two models (`claude-opus-5-6`, `claude-sonnet-5-6`); those who wrote the examples saw the notes and the instruction only. Committed before any plugin was scored on it, and after the plugin change (`1bb8a03d`).

This session knows the names of the topics and what a script says about the shape. It has scored nothing on the set and has not opened it. One check of what the agents had opened printed two lines of it, one request and part of one example, both about the topic tox; the plugin change was committed before that. Two of the 100 short ordinary requests also occur in an earlier set, word for word; they were left in.

`work/`: the work set, for rehearsals only, with r's eight requests.

## Counting

`probe.py <plugin of r> <plugin of t>` on Windows Server 2025, Ubuntu 26.04 and macOS 15 with three seeds: nine jobs, `run.yml`, in one run of the checks workflow with all its other jobs, on a checkout that has t's plugin. SEED puts the topics in another order, which decides ties only: the runs repeat one result and are not independent samples. No session is started. `judge.py <folder>` reads the logs of all jobs and applies the list below. One rehearsal with TRIAL=1 on the work set, seeds 8311 to 8313; then the takeover session counts once on the held-back set, seeds 8301 to 8303. If a job breaks before it has printed its counts, it is started again; a job with counts is not.

**The rehearsal** (run 51398279950, plugin and tools of `8d53a845`, 58 of 58 jobs passed) gave the counts of the table above in all nine jobs. Conditions 1 and 6 failed there, as known before (68 with Sonnet's examples, 44 against 46), and so did 10: saving a note on macOS took 71, 9 and 79 ms more. That was the way of measuring. With 72 saves each on five machines (run 51645864652) t was between 18 ms quicker and 18 ms slower than r. In blocks of 8, as the probe had them, two copies of r differed by up to 150 ms, and by more than 60 in 7 of 45 blocks. **Changed because of it, before the count:** the probe makes 24 saves with each version in place of 8, each version first in half of them, and takes the median of the pairs. The limit of 60 ms (200 on Windows) stays, and so does everything else. A second rehearsal, seeds 8321 to 8323, only tries this; its result is in the report of the hand-in.

## What follows, fixed beforehand

**Released, and item 7 closed as reached,** if all of these hold in every run, t against r. "Together" is the sum over the examples of both writers. Limits on time hold for the median of the three seeds of a system. They are the conditions of s, with their numbers.

1. **found is at least 70 of 100 with each writer's examples** (requests by Opus, as in the experiments before).
2. **Ordinary requests that bring up a note,** 200 single ones, are together not more than with r.
3. **Long requests,** six ordinary ones in one, 100 of them, are together not more than with r.
4. `wrong`, every wrong topic over the requests with words, those without and the short ordinary ones, is together not more than with r.
5. `same`, 60 requests that share words with their note, is together at most 3 of 120 lower.
6. `found, second writer` is not lower than with r, with each writer's examples.
7. t finds together at most 8 of 400 fewer than r and brings up at most 4 of 400 ordinary ones more. For s this was an arm of its own, the new weighing with r's eight requests. That arm is t itself, so the arm is left out and the comparison with r is kept.
8. Without examples everything counted is the same as with r.
9. An ordinary request takes at most 1 ms more than with r (3 on Windows), and no text that names no topic gets longer.
10. The long request of 40,000 letters takes at most 0.1 s more; saving a note beside 120 others at most 60 ms more (200 on Windows).
11. Every script check passes on all systems, and no part of the script is longer than 600 lines. New: a check that fails only on its own time limit, in code this change does not touch, is started again once, and both results are reported. It counts as passed if it passes then.

**If any condition fails, t is not released and item 7 is closed with the numbers.** No fourth set, no further variant.

## What a pass would not show

- Homes with fewer topics, and requests about topics without notes: see the table above. There t brings up more notes that nobody needs.
- This is the third held-back set for this item. Three tries make it easier for one of them to pass by chance. The numbers of all three are reported together, whatever comes out.
- No session with a real model: whether Claude writes requests this good while it is busy with the user's work, and how often it leaves them out.
- No request by a person. All of the material is made up by two models, in English.

## Result

Counted once together with the others of 274 to 280, on commit `9213674f` ([run](https://github.com/koenrohrer/self-improve/actions/runs/51659878135)), judged with this experiment's judge:

```
r c3a62280 v e5c3b271 seeds 8301 8302 8303
condition 1: NO, opus 60 -> 67, sonnet 66 -> 74 of 100
condition 2: yes, opus 10 -> 7, sonnet 9 -> 6 of 200, together 19 -> 13, without words 21
condition 3: yes, opus 30 -> 20, sonnet 30 -> 24 of 100, together 60 -> 44
condition 4: yes, opus 9 -> 9, sonnet 9 -> 5, together 18 -> 14
condition 5: yes, opus 54 -> 49, sonnet 53 -> 57 of 60, together 107 -> 106
condition 6: yes, opus 53 -> 53, sonnet 62 -> 67 of 100
condition 7: yes, found of 200: opus 113 -> 120, sonnet 128 -> 141; ordinary of 200: opus 10 -> 7, sonnet 9 -> 6
condition 8: yes, r [0, 0, 40, 9, 12], t [0, 0, 40, 9, 12]
condition 9: yes, ms more without words, opus, sonnet: {'windows-2025': [0.0, 0.9, 0.9], 'ubuntu-26.04': [-0.0, 0.2, 0.4], 'macos-15': [0.0, 0.6, 0.7]}, longer texts 0
condition 10: yes, s more for 40,000 letters, first and later: {'windows-2025': [-0.02, -0.01], 'ubuntu-26.04': [0.0, -0.01], 'macos-15': [0.06, -0.01]}; ms more to save a note: {'windows-2025': -7, 'ubuntu-26.04': -2, 'macos-15': -2}
condition 11: yes, 47 of 47 jobs passed; they ran on v's plugin: yes; longest part 593 lines
the held-back set: set
FAILED: 1
```

**Condition 1 did not hold.** The change is not in 0.2.135, and by the plan item 7 is closed for good.
