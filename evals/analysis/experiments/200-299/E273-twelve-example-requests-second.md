# Experiment 273: a note is found by meaning, with twelve example requests, second count on a new set

**Counted:** r is `ddf8f833` (0.2.134), v, called s, is `b929eb45`, as in [272](E272-twelve-example-requests.md). A second attempt, declared as one. The set, the judge and the probe lie here in `E273-set/`; the change is `E272-variant.patch`.

**Where the plan was.** It was not on `main` before the run, as step 5 of `dev/RELEASING.md` asks. It was pushed on the public side branch `side/meaning-4` (`dev/drafts/meaning-4/plan.md`) at 16:32 UTC on 2026-12-23, and the set at 16:36 UTC, seconds before the run. The run began at 16:36 UTC. It came to `main` only with this record, after the result was known.

## Plan, as it stood at the run

Written on 2026-12-23, after the first count was known and before the new set was written. "Above" means the plan of [272](E272-twelve-example-requests.md).

A fresh set was asked for after the first count was reported. The question, both arms, the eleven conditions and `judge.py`'s limits stay as they are above; the plugin is the one that was counted first (`b929eb45`), not a line changed. Nothing in the first set was looked at to change anything.

- **Set:** `set2/`, made by the same briefs, by fresh agents of the same two models: 30 topics that no set before it used, 120 notes, and as many requests of each kind as in the first. The session sees the names of the topics and what a script says about the shape, not the texts.
- **Run:** once, `run.yml` with SET_DIR=set2, seeds 8201 to 8203, with all other jobs of the checks. If a job breaks before it has printed its counts, that job is started again; a job with counts is not.
- **What follows:** if all eleven conditions hold, s can be released and item 7 closed. A failure of condition 11 in a check that has nothing to do with this change is named, that job alone is started again once, and both results are reported; whether that is enough is the takeover's decision. If any other condition fails, s is not released, and this session advises to close the item as not reachable with a script: no third set.
- **Both counts are reported,** whatever comes out. Two tries make it easier for one of them to pass by chance, so the sum of both sets is given as well.

## Result

Counted once on 2026-12-23 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51383633111), 58 jobs, all passed), the same counts with the examples in all nine jobs. `judge.py` says:

```
r ddf8f833 v b929eb45c9044e991ede638ecd540d21fa2af954 seeds 8201 8202 8203
condition 1: NO, opus 73 -> 72, sonnet 67 -> 63 of 100
condition 2: yes, opus 7 -> 5, sonnet 9 -> 3 of 200, together 16 -> 8, without words 16
condition 3: yes, opus 19 -> 12, sonnet 21 -> 13 of 100, together 40 -> 25
condition 4: yes, opus 2 -> 0, sonnet 7 -> 3, together 9 -> 3
condition 5: yes, opus 49 -> 50, sonnet 46 -> 45 of 60, together 95 -> 95
condition 6: NO, opus 55 -> 49, sonnet 64 -> 55 of 100
condition 7: yes, found of 200: opus 128 -> 139, sonnet 131 -> 139; ordinary of 200: opus 7 -> 8, sonnet 9 -> 8
condition 8: yes, r [1, 0, 31, 9, 7], s [1, 0, 31, 9, 7]; r [1, 0, 32, 9, 7], s [1, 0, 32, 9, 7]
condition 9: yes, ms more without words, opus, sonnet: {'windows-2025': [-0.0, 0.5, 0.8], 'ubuntu-26.04': [0.1, 0.1, 0.2], 'macos-15': [-0.0, 0.3, 0.4]}, longer texts 0
condition 10: yes, s more for 40,000 letters, first and later: {'windows-2025': [0.01, 0.01], 'ubuntu-26.04': [0.0, 0.0], 'macos-15': [-0.05, 0.0]}; ms more to save a note: {'windows-2025': 39, 'ubuntu-26.04': -4, 'macos-15': -112}
condition 11: yes, 47 of 47 jobs passed; they ran on v's plugin: yes; longest part 591 lines
the held-back set: set2
FAILED: 1, 6
```

**Not released: conditions 1 and 6 failed.** With Sonnet's examples 63 of 100 were found, 70 were asked for, and with each writer's examples s found fewer than r, of the requests by either writer. Wrong notes fell from 9 to 3. As the plan says, there is no third set for this change.

Both sets together, 272 and 273, given because the plan asks for it; it decides nothing:

| | r | s | the new weighing with r's eight requests |
|---|---|---|---|
| found, requests by Opus, of 400 | 277 | 283 | 312 |
| found, requests by Sonnet, of 400 | 224 | 222 | 250 |
| ordinary requests with a note, of 800 | 46 | 26 | 46 |
| six in one, of 400 | 84 | 52 | 67 |
| wrong | 22 | 17 | 21 |
| same, of 240 | 197 | 200 | 203 |

- **What the change does** is name fewer notes that nobody needs. It does not find more: the gain of 14 and 13 on the set it was built on was fitted to that set.
- **The third column** was seen after the counts, in an arm that was there to protect older notes, and picked because it looked good. On the first set it would have failed condition 4 (15 wrong notes against 13), and on the set it was built on condition 1 (68 with Sonnet's examples). It is the last candidate for item 7, with a plan and a set of its own on the branch `side/meaning-5`.
- **Not covered:** why twelve requests do worse than eight on new material; sessions with a real model; requests by a person; other languages than English.
