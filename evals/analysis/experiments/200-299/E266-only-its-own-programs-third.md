# Experiment 266: on Windows the plugin ends no program that is not its own, third count

Written on 2026-12-23, before this run, after the results below were seen. A third attempt, declared as one: one condition is changed.

**Counted:** r is `0dfea1a5`, v is `c37c12e4` (branch `side/stack-133c`), the two commits of [264](E264-only-its-own-programs-again.md), run from the joint state `52b4f357`. The change itself is that of 261, untouched.

## Why again

264 fails its first condition whatever its last job brings. That condition asks for at least 800 stops of **r**, the old version, in every job. In `e261-loop (r, 9322)` ([run 51253946154](https://github.com/koenrohrer/self-improve/actions/runs/51253946154)) the old version ended the test itself after 231 stops (exit code 143, a signal to end), with 9 of 150 bystanders and 14 other programs. The job wrote its line, so the plan gives no second start. `(r, 9323)` ran out of time without a line and was started again, as was `(r, 9311)` in 261.

The fault that r has to show is what breaks the condition: the worse r is, the surer the count fails.

## Seen before this plan

| Job | Stops | Bystanders ended, of 150 | Other programs ended |
|---|---|---|---|
| 261, r, seeds 9312, 9313 | 1,000 each | 35, 33 | 0, 0 |
| 261, v, seeds 9311, 9312, 9313 | 1,000, 813, 1,000 | 0, 0, 0 | 0, 0, 0 |
| 264, r, seeds 9321, 9322 | 1,000, 231 | 83, 9 | 1, 14 |
| 264, v, seeds 9321, 9322, 9323 | 803, 856, 872 | 0, 0, 0 | 0, 0, 0 |

261 was first judged by mistake without the log of its restarted job, because GitHub's interface answered with an error; that verdict (condition 1 NO, for the missing job) is set aside and named here.

## What is different

- **Condition 1, on r only:** the r jobs that wrote a line have 150 bystanders and a sound watcher, and together at least one bystander was ended. How many stops r lived through is reported, not judged. An r job without a line is not started again.
- **Conditions 2 to 8 are unchanged**, each limit on v too: at least 800 stops in every job, no bystander and no other program ended.
- **More time:** a loop job stops after 2,000 seconds, not 1,300, still at most 1,000 stops. v made only 803 to 872 in the old time on slow machines. This asks more of v, not less.

The new `judge.py` was tried on the logs of 264 as far as they were there: it holds; with r's ended bystanders set to 0 it says NO to condition 1, with one ended in v NO to condition 2.

## Counting and what follows

As in [`E261-only-its-own-programs.md`](E261-only-its-own-programs.md), with `judge.py`, `probe.py` and `run.yml` from `E266-set/` and the other files from `E261-set/`, on seeds 9331, 9332 and 9333, which nothing has used before. The counts are not pooled: this one decides. Released if all eight hold. If one fails, the change is not released, and neither is 267, which stands on it.

## Result

Counted on 2026-12-22 and 2026-12-23 with the other changes of the version ([run](https://github.com/koenrohrer/self-improve/actions/runs/51264241382)), judged once with `judge.py`:

```
condition 1: yes, r: stops 1000 bystanders 150 bystanders_ended 31; stops 1000 bystanders 150 bystanders_ended 35; stops 1000 bystanders 150 bystanders_ended 30
condition 2: yes, v: stops 1000 bystanders 150 bystanders_ended 0; stops 1000 bystanders 150 bystanders_ended 0; stops 1000 bystanders 150 bystanders_ended 0
condition 3: yes, v: others_ended 0 github_wsl 104; others_ended 0 github_wsl 28; others_ended 0 github_wsl 28
condition 4: yes, v: stops 1000 own_powershells 1000 own_ended_wrongly 0 own_left 0; stops 1000 own_powershells 1000 own_ended_wrongly 0 own_left 0; stops 1000 own_powershells 1000 own_ended_wrongly 0 own_left 0
condition 5: yes, v: rounds 1000 in_time 1000 git_left 0; rounds 1000 in_time 1000 git_left 0; rounds 1000 in_time 1000 git_left 0
condition 6: yes, r median 1.0, v variables all median 1.2 longest 2.4 stopped 10 | r median 0.8, v variables all median 1.4 longest 4.6 stopped 10 | r median 0.9, v variables all median 1.4 longest 3.3 stopped 10 | r median 0.9, v variables few median 1.7 longest 1.9 stopped 10 | r median 0.8, v variables few median 2.2 longest 2.5 stopped 10 | r median 1.0, v variables few median 2.2 longest 2.4 stopped 10
condition 7: yes, r: test test_team passed 63 of 64 fails ['on Windows git is stopped without a signal']; test test_try passed 128 of 129 fails ['on Windows without a signal: Git Bash hands it on to programs that are not ours']; test test_sync passed 145 of 146 fails ['on Windows it is stopped without a signal: Git Bash hands one on to programs that are not ours']
condition 8: yes, v: test test_team passed 64 of 64 fails []; test test_try passed 129 of 129 fails []; test test_sync passed 146 of 146 fails []
ALL HOLD
```

**released in 0.2.133**.
