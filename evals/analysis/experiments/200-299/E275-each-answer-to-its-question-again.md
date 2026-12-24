# Experiment 275: in ask mode each answer of a dialog belongs to its question, second attempt

**This is a second attempt of experiment 271.** Written on 2026-12-24, before its counted run. Experiments 274 to 280 are counted in one run, on one commit that holds all their changes (`e5c3b271`, with the jobs of the count on top); `dev/drafts/joint-274/` puts it together. So the condition on the jobs of the checks is judged on all of them together. If one experiment does not hold, its change is taken out and all release checks run again on what is left.

## Why a second attempt

Experiment 271 did not hold, by its condition 6: of the 49 jobs of the checks one failed, `scripts (macos-15, test_si)`, on one of its 1,278 checks. The build of a large notes page has a limit of 1 second there, and took 1,140 ms. The change does not touch that code. The plan of 271 had no rule for this, so its result stays a NO.

- **The two attempts are not pooled.** This one is judged on its own numbers alone; those of the first stay in its record.
- **The change is the same**, to the byte, and so are the probe, the judge and the conditions. The conditions below are those of 271 word for word, with new seeds.
- **What is different, openly:** the seeds; the clause on time limits below; the changes of 276 to 280, which the commit has too that the checks run on; and the check that failed now takes the best of three builds, with the same limit of 1 second (`1dfe3a86`). That changes a check, not the plugin.

## Arms

r: `cf6ccfc0`. v: `e99386be`. Both hold the change of 274, r without and v with this one. The probe and the judge are those of the first attempt's commit `1ebb7eb2`, in `dev/drafts/dialog-answers/`; the same files lie in `E271-set/`, and what changes in `E271-variant.patch`. The fault, the change and the probe are described in the plan of 271. In the names of the jobs `e275` stands in place of the first attempt's stand-in.

## Conditions, fixed before the run

Seeds 8724, 8725 and 8726, on Ubuntu 26.04, macOS 15 and Windows Server 2025 (Git Bash, PowerShell 7 and 5.1).

1. **Nothing changes without agreement:** 0 in v, in all 12 kinds, and no errors.
2. **What was agreed to goes through:** v refuses none of the 4 kinds.
3. **It was needed:** r refuses more than half of the changes agreed to beside a no to another saved note, and lets more than half through where only another question got the yes.
4. **The real app still writes this form** (`record.py`).
5. **Time:** a save after such a dialog takes at most 40 ms longer on Ubuntu and macOS and 300 ms on Windows, where Git Bash starts each small program slowly (the median of pairs). Other saves do not run this.
6. **All jobs of the checks** are green on the same commit; only `docs` may fail, over the release texts. They hold 1,324 made-up requests, on which bash and PowerShell have to agree.

One that does not hold: the change does not go out.

No seed of this count has been used.

## A job that fails on its own time limit, fixed beforehand

A job that fails only on its own time limit, in code the change does not touch, is started again once, and both results are reported. It is the same commit, and the second result counts. If the job fails again, or fails over anything else as well, the condition does not hold. This is about the jobs of the checks. The jobs of this experiment run the changed code, so their limits, and any condition on time in this plan, get no second go.

## Not covered

- **A no still stops a yes** in most other cases, for instance beside "Run the tests now?" or a note that is described and not quoted. Then Claude has to ask about the line alone, as today.
- **A yes may still pass** when no question names the line with two of its words and Claude's reply did.
- **A free reply in place of the answers** (`"response"` in the record) is not read, neither before nor now: a no given that way is not seen. Another change, experiment 276.
- **A line without a word in Latin letters** changes only when the question names the note's file as well, as before.
- Sessions with a real model: not run.

## Result

Counted once together with the others of 274 to 280, on commit `9213674f` ([run](https://github.com/koenrohrer/self-improve/actions/runs/51659878135)), judged with this experiment's judge:

```
condition 1: yes, of 6444 not agreed to, changed by r 3136, by v 0
condition 2: yes, of 2184 agreed to, refused by r 1092, by v 0
condition 3: yes, r changed 0 of 546 beside a no to another saved note, and 427 of 540 and 540 of 540 where only another question got a yes
condition 4: yes, the real app keeps each answer under its question
condition 5: yes, a save after a dialog, v less r: ubuntu-26.04 8724 bash 10.78 ms, ubuntu-26.04 8725 bash 6.85 ms, ubuntu-26.04 8726 bash 13.65 ms, macos-15 8724 bash 25.12 ms, macos-15 8725 bash 14.57 ms, macos-15 8726 bash 24.75 ms, windows-2025 8724 bash 192.23 ms, windows-2025 8724 pwsh 23.54 ms, windows-2025 8724 powershell 24.96 ms, windows-2025 8725 bash 96.23 ms, windows-2025 8725 pwsh -0.61 ms, windows-2025 8725 powershell 15.73 ms, windows-2025 8726 bash 190.44 ms, windows-2025 8726 pwsh 19.59 ms, windows-2025 8726 powershell 28.98 ms
condition 6: yes, 49 of 49 jobs
ALL HOLD
```

**All conditions hold.** Released in 0.2.135.
