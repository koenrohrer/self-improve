# Experiment 265: a note is found by requests that need it, without 259 below it

Written on 2026-12-22, before this run. A second count of experiment 262 on another base, and declared as one.

**Counted:** r is `c37c12e4`, v is `746c1ef2` (branch `side/stack-133c`, one commit per change), run from the joint state `434ef4d2`.

## Why again

Experiments 252 to 262 were counted side by side ([run 51245053330](https://github.com/koenrohrer/self-improve/actions/runs/51245053330)), each on the one before it. **Experiment 259 failed**: 2 of 3,600 saves were refused. Its plan and the note with all the plans say that what stands on a failed change is not released from that run, so 259 is taken out and the three changes after it are counted again on a state that never had it.

The change is the same, line for line (`E262-variant.patch`; the two commits have the same `git patch-id`). Nothing in it, in the probe or in the judge was altered after the first count.

## Seen before this plan

Of the nine conditions of 262 the first failed: found with Opus's words 54 -> 69 of 100, with Sonnet's 45 -> 77, and 70 were needed with each. The other eight held.

**The requests are no longer new.** The set in `E262-set/` has been scored once. The change was not touched since, so it cannot have been fitted to them, but this count is a repeat on known requests and not a second look at new ones. The same 69 is to be expected.

## Counting and what follows

As in [`E262-found-by-meaning.md`](E262-found-by-meaning.md), with its files in `E262-set/`, its conditions and its limits, on seeds 7021, 7022 and 7023, which nothing has used before. The two counts are not pooled: this one decides. The second outcome of 262 applies too: if only the first condition fails and at least 15 more are found with each writer, the change is released as an improvement and item 7 stays open with the numbers of both counts. Item 7 is not closed by this count, even if the first condition holds here.

## Result

Counted on 2026-12-22 and 2026-12-23 with the other changes of the version ([run](https://github.com/koenrohrer/self-improve/actions/runs/51253946154)), judged once with `judge.py`:

```
condition 1: NO, opus 54 -> 69 of 100; sonnet 45 -> 77 of 100
condition 2: yes, opus all three 49 -> 26, single ones 13 -> 10, without words 30, long ones 36 -> 16; sonnet all three 51 -> 23, single ones 13 -> 10, without words 30, long ones 38 -> 13
condition 3: yes, opus 11 -> 10; sonnet 11 -> 6
condition 4: yes, opus 45 -> 49; sonnet 52 -> 54
condition 5: yes, opus 33 -> 48; sonnet 28 -> 68
condition 6: yes, r [1, 43, 12, 18], s [1, 43, 12, 18]
condition 7: yes, ms more without words, opus, sonnet: {'windows-2025': [0.6, -1.5, -1.3], 'ubuntu-26.04': [0.3, -1.1, -0.9], 'macos-15': [0.3, -0.8, -0.6]}, longer texts 0
condition 8: yes, s more, first and later: {'windows-2025': [-0.02, -0.03], 'ubuntu-26.04': [-0.09, -0.1], 'macos-15': [-0.16, -0.04]}
condition 9: yes, 44 of 44 jobs passed; they ran on v's plugin: yes; longest part 583 lines
only 1 fails; found at least 15 more with each writer: yes, released as an improvement and item 7 stays open (15 more)
FAILED: 1
```

Only the first condition fails, by one request with Opus's examples, in every one of the three counts (262, 265, 267). The change was not touched between them.

Its second outcome holds, but it stood on experiment 264, which failed; counted again as 267.
