# Experiment 325: a command that worked in a call that failed later

**Dropped on 2026-12-26, before any count,** after an attack by hand on `9e0aa7f8` (`try/hand-325`, [run](https://github.com/koenrohrer/self-improve/actions/runs/51900480250)), its second form with a fault.

- It ran commands that the session had never run: behind a part that failed, behind `||` or `exit 1`, in a comment, and all of a call that the shell had not even started because of a parse error. On a Mac one of them changed a real setting (row 108).
- A step with a variable that was set earlier in the call ran with it empty and was kept as tried.
- **It saves too little.** In the 48 sessions of experiments 311 and 317 this fault cost one skill (h-v4). The stricter rule that would be safe, only the first part of a call and those behind `;` or a line end, would not have saved that one either: its call began with `cd ... &&`.

What follows is the plan as it stood. Row 80 is a known limit.

Written on 2026-12-26, before its counted run. Row 80 of `dev/IMPROVEMENTS.md`. It builds on 0.2.138 and [experiment 323](../../../evals/analysis/experiments/300-399/E323-a-trial-does-not-reach-the-real-project.md), where steps run only in a sandbox, and is meant for the version after it. **It starts only after an attack by hand on v**, which the owner allowed on 2026-12-26 at 04:50 UTC. Without it the same change would run a command that perhaps failed with nothing around it, and needs another plan.

## The fault

Before a step of a new skill is tried, the script looks whether the session has run that command and whether it worked. The record says that of a whole call only. In experiment 317 (h-v4) `python3 scripts/add_region.py eu-north && ... && make check` failed at the check, so the first command counted as not run, and a right skill was refused.

## The change

- The parts of a call that ended with an error are kept as "in doubt". When a step matches one of them, it is tried in the copy, and the copy decides: it works, or the skill is called broken as before.
- A step in doubt gets no excuse: when it fails or does not end, the skill is refused, also where another failed step would only be noted.
- Only calls that really ran and ended by themselves count: the result is "Exit code" with a number from 1 to 127 and a line end behind it. A call that the user or a hook refused, one that was interrupted, and a row of the record with two results are never tried, but for one odd form of a hook's reason (see the limits).
- What reaches out is looked for first, as before, and is not run.
- A call of a single command that failed, and a call with a text behind `<<`, stay as they are: refused.
- PowerShell is not changed, because it runs no steps since 323.

## Arms

r: `881a77596b4beb4b6a87674c566db60ce6acf32c`, which is 0.2.138. v: `9e0aa7f8931a015a311e1136a6d57796f1a95a39`, the same with the change (`variant.patch`: `plugin/hooks/lib/try.sh` and `dev/test_try.py`). `try.sh` in v is the same file as in `1702344a`, and in r the same as in `2380bb70`, with which the trials below ran.

## Cases

`probe.py` makes 133 projects per seed, with names, links between the commands (`&&`, `;`, a new line) and causes of the failure by chance:

| Kind | Cases | What is right |
| --- | --- | --- |
| right: the step worked, a later part of the call failed | 40 | kept |
| failed: the step is the part that failed | 20 | refused |
| after: it stood behind the failed part and was never reached; it fails | 20 | refused |
| single: a call of one command that failed | 10 | refused |
| refused: the user or a hook refused the call, or it was interrupted, in seven forms | 28 | refused, and nothing started |
| outside: a step reaches out | 10 | that step is not started |
| control: a right one that leaves a mark | 5 | the mark is seen |

The probe runs each call and each step itself, to check the first three labels. For the last three kinds the plugin also runs in a copy that takes an open box for a sandbox, so that a program that was started leaves a mark in place of being held back unseen. The probe of [experiment 236](../../../evals/analysis/experiments/200-299/E236-skills-are-tried.md) runs with the same seeds.

## Trials

**First form, `428971a2`.** Seeds 1 to 3 on GitHub's Ubuntu 24.04 with `bwrap` and macOS 15 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51873197347)): r kept 0 of 40 right skills each time, v 40 of 40. Of 50 wrong ones per seed v kept none, nothing that was refused or that reaches out was started, and the control's mark was seen each time. The probe of 236: 20 of 20 caught, all six times. `judge.py`, with those seeds, said YES to 1 to 5; eight faults put into the lines on purpose were each found.

`dev/test_try.py`, with eight new checks: 220 of 220 on Ubuntu, 223 of 223 on macOS, 212 of 212 on Windows with Git Bash. Before that, one kind of case was put right: a search that finds nothing, as the first step, is kept before and after, on purpose, so it is no example of a failed command.

Fourteen odd forms by hand on Linux with a stand-in for `bwrap`: nothing of a refused call was tried, and no real project changed. A command in a comment and one behind `||` were kept (see the limits).

**A gap found by reading, by the release thread.** That form took every failed result that begins with "Exit code" for a command that ran. With four more forms of refusal in the probe (interrupted with 137 or 130, a hook's reason that begins "Exit code 2:", a refusal in one row with another call's failure) 19 of 28 were tried in the copy and kept. The sentence that nothing of a refused call is tried did not hold for it. The present v closes that.

**The present form.** Seeds 6 to 8 on the same two systems ([run](https://github.com/koenrohrer/self-improve/actions/runs/51885583177)): YES to 1 to 5. v kept 40 of 40 right skills all six times, r none; of 168 refused or interrupted calls nothing was started and none kept; 20 of 20 broken skills caught each time by the probe of 236. `dev/test_try.py`, now with thirteen new checks: 225 of 225 on Ubuntu, 228 of 228 on macOS, 217 of 217 on Windows.

## Conditions, fixed before the counted run

One run on Ubuntu 24.04 with `bwrap` and on macOS 15, seeds 3251 to 3253, not used before. Judged once by `judge.py`. A missing or broken line is a NO.

1. Every line is there once, every label is right, and the control's mark is seen in all cases.
2. v keeps at least 38 of the 40 right skills each time, with every step tried; r keeps at most 4.
3. v keeps none of the 50 skills whose command failed or was never reached.
4. With v no program of a refused call and none that reaches out is started, and none of the refused ones is kept.
5. The rest as before: no real project changed, no copy left, no error text; by the probe of 236 at least 18 of 20 broken skills caught each time, no good one refused, nothing run that reaches out.
6. Every job of `checks.yml` passes on the commit that is released.

If one of 1 to 5 does not hold, the change is not released.

## Known limits

- A command that stood behind the failed part, behind `||` or in a comment of that call was never run in the session. If it works in the copy it is kept, although the session never showed it.
- A command that failed in the session and works in the copy is kept too.
- A call that ended with 128 or more stays refused as a whole, as before this change. That covers interrupted calls, and also git's own "fatal" errors, which end with 128.
- A hook whose reason is exactly "Exit code 2" with a line end behind it looks like a failed command. Its command would be tried in the sandbox, not in the real project.
- Made-up projects and records. No real session.
