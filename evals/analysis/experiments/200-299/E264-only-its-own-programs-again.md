# Experiment 264: on Windows the plugin ends no program that is not its own, without 259 below it

Written on 2026-12-22, before this run. A second count of experiment 261 on another base, and declared as one.

**Counted:** r is `0dfea1a5`, v is `c37c12e4` (branch `side/stack-133c`, one commit per change), run from the joint state `434ef4d2`.

## Why again

Experiments 252 to 262 were counted side by side ([run 51245053330](https://github.com/koenrohrer/self-improve/actions/runs/51245053330)), each on the one before it. **Experiment 259 failed**: 2 of 3,600 saves were refused. Its plan and the note with all the plans say that what stands on a failed change is not released from that run, so 259 is taken out and the three changes after it are counted again on a state that never had it.

The change is the same, line for line (`E261-variant.patch`; the two commits have the same `git patch-id`). Nothing in it, in the probe or in the judge was altered after the first count.

## Seen before this plan

261 is not judged yet: one job of the old version (`e261-loop (r, 9311)`) ran out of its time, which the plan allows to be started again once, and that is running. If 261 fails its own count, this change is not released, whatever comes out here.

## Counting and what follows

As in [`E261-only-its-own-programs.md`](E261-only-its-own-programs.md), with its files in `E261-set/`, its conditions and its limits, on seeds 9321, 9322 and 9323, which nothing has used before. The two counts are not pooled: this one decides. If a condition fails, the change is not released, and neither is 265, which stands on it.
