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

## Result

Counted on 2026-12-22 and 2026-12-23 with the other changes of the version ([run](https://github.com/koenrohrer/self-improve/actions/runs/51253946154)), judged once with `judge.py`:

```
condition 1: NO, r: stops 1000 bystanders 150 bystanders_ended 83; stops 231 bystanders 150 bystanders_ended 9; stops 1000 bystanders 150 bystanders_ended 68
condition 2: yes, v: stops 803 bystanders 150 bystanders_ended 0; stops 856 bystanders 150 bystanders_ended 0; stops 872 bystanders 150 bystanders_ended 0
condition 3: yes, v: others_ended 0 github_wsl 80; others_ended 0 github_wsl 84; others_ended 0 github_wsl 82
condition 4: yes, v: stops 803 own_powershells 803 own_ended_wrongly 0 own_left 0; stops 856 own_powershells 856 own_ended_wrongly 0 own_left 0; stops 872 own_powershells 872 own_ended_wrongly 0 own_left 0
condition 5: yes, v: rounds 803 in_time 803 git_left 0; rounds 856 in_time 856 git_left 0; rounds 872 in_time 872 git_left 0
condition 6: yes, r median 1.0, v variables all median 1.2 longest 3.7 stopped 10 | r median 1.0, v variables all median 1.3 longest 4.7 stopped 10 | r median 1.0, v variables all median 1.4 longest 1.5 stopped 10 | r median 0.9, v variables few median 2.1 longest 2.2 stopped 10 | r median 1.0, v variables few median 2.0 longest 2.0 stopped 10 | r median 0.9, v variables few median 1.7 longest 6.4 stopped 10
condition 7: yes, r: test test_team passed 63 of 64 fails ['on Windows git is stopped without a signal']; test test_try passed 128 of 129 fails ['on Windows without a signal: Git Bash hands it on to programs that are not ours']; test test_sync passed 145 of 146 fails ['on Windows it is stopped without a signal: Git Bash hands one on to programs that are not ours']
condition 8: yes, v: test test_team passed 64 of 64 fails []; test test_try passed 129 of 129 fails []; test test_sync passed 146 of 146 fails []
FAILED: 1
```

The first condition asks for at least 800 stops of the old version in every job. In the job with seed 9322 that version ended the test after 231 stops, with 9 of 150 uninvolved programs and 14 others.

Failed on a condition about the old version; counted again as 266.
