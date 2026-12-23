# Experiment 263: a letter with the byte A0 in ask mode's lock, without 259 below it

Written on 2026-12-22, before this run. A second count of experiment 260 on another base, and declared as one.

**Counted:** r is `cb14877f`, v is `0dfea1a5` (branch `side/stack-133c`, one commit per change), run from the joint state `434ef4d2`.

## Why again

Experiments 252 to 262 were counted side by side ([run 51245053330](https://github.com/koenrohrer/self-improve/actions/runs/51245053330)), each on the one before it. **Experiment 259 failed**: 2 of 3,600 saves were refused. Its plan and the note with all the plans say that what stands on a failed change is not released from that run, so 259 is taken out and the three changes after it are counted again on a state that never had it.

The change is the same, line for line (`E260-variant.patch`; the two commits have the same `git patch-id`). Nothing in it, in the probe or in the judge was altered after the first count.

## Seen before this plan

All five conditions of 260 held.

## Counting and what follows

As in [`E260-a0-in-the-lock.md`](E260-a0-in-the-lock.md), with its files in `E260-set/`, its conditions and its limits, on seeds 9241, 9242 and 9243, which nothing has used before. The two counts are not pooled: this one decides. If a condition fails, the change is not released, and neither are 264 and 265, which stand on it.

## Result

Counted on 2026-12-22 and 2026-12-23 with the other changes of the version ([run](https://github.com/koenrohrer/self-improve/actions/runs/51253946154)), judged once with `judge.py`:

```
condition 1: yes, v refused at least 400 of 400; r on Windows with no language 350 to 350
condition 2: yes, 5040 harmless calls
condition 3: yes, changed after 6 to 6 of 16 messages, as in r
condition 4: yes, most, v less r: windows-2025 +0.07 ms (short), windows-2025 +0.8% (long), ubuntu-26.04 +0.05 ms (short), ubuntu-26.04 +0.2% (long), macos-15 +0.07 ms (short), macos-15 -1.5% (long)
condition 5: yes, with r 3 new checks looked for, 0 others fail; 46 jobs of the checks workflow, 0 complaints
ALL HOLD
```

**released in 0.2.133**.
