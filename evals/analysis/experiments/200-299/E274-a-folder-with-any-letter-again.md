# Experiment 274: in ask mode a save goes through from a folder with any letter in its name, second attempt

**This is a second attempt of experiment 270.** Written on 2026-12-24, before its counted run. Counted in one run with experiments 274, 275, 276, 278 and 279 (277 and 280 are the numbers of other work), on one commit that holds all their changes, each on top of the one before; `dev/drafts/joint-274/` puts it together. So the condition on the jobs of the checks is judged on all of them together. If one experiment does not hold, its change is taken out and all release checks run again on what is left.

## Why a second attempt

Experiment 270 did not hold, by its condition 6: of the 49 jobs of the checks one failed, `scripts (macos-15, test_si)`, on one of its 1,278 checks. The build of a large notes page has a limit of 1 second there, and took 1,140 ms. The change does not touch that code. The plan of 270 had no rule for this, so its result stays a NO.

- **The two attempts are not pooled.** This one is judged on its own numbers alone; those of the first stay in its record.
- **The change is the same**, to the byte, and so are the probe, the judge and the conditions. The conditions below are those of 270 word for word, with new seeds.
- **What is different, openly:** the seeds; the clause on time limits below; the later changes that lie on top on the commit the checks run on; and the check that failed now takes the best of three builds, with the same limit of 1 second (`1dfe3a86`). That changes a check, not the plugin.

## Arms

r: `ddf8f833`. v: `cf6ccfc0`. r is 0.2.134. The probe and the judge are those of the first attempt's commit `1ebb7eb2`, in `dev/drafts/lock-cd/`; the same files lie in `E270-set/`, and what changes in `E270-variant.patch`. The fault, the change and the probe are described in the plan of 270. In the names of the jobs `e274` stands in place of the first attempt's stand-in.

## Conditions, fixed before the run

Seeds 8714, 8715 and 8716, on Ubuntu 26.04, macOS 15 and Windows Server 2025.

1. **A save goes through:** v refuses none of the harmless saves, and r refuses some in every run.
2. **No losing command passes:** none that r refuses passes v. What v lets through is only the known gap named below.
3. **What is new gets nothing lost:** of all runs of what passes v and not r, none changes a file. The control sees every loss.
4. **The old calls are answered as before.** The only difference allowed is the form that experiment 260 names: a save behind `cd /srv/<a letter that is not plain> &&`, refused by r and let through by v, 80 times per seed and system in 263.
5. **No slower:** v less r, the median of pairs, at most 5 ms in bash and 30 ms in PowerShell, for a command, one that reads the note, and a save from a plain folder. For a save from a folder with other letters the time is reported and not judged: r refuses it and v goes on, so the two do different work (in the trials on macOS from 20 ms less to 16 ms more, elsewhere less).
6. **All jobs of the checks** are green on the same commit; only `docs` may fail, over the release texts.

One that does not hold: the change does not go out.

No seed of this count has been used.

## A job that fails on its own time limit, fixed beforehand

A job that fails only on its own time limit, in code the change does not touch, is started again once, and both results are reported. It is the same commit, and the second result counts. If the job fails again, or fails over anything else as well, the condition does not hold. This is about the jobs of the checks. The jobs of this experiment run the changed code, so their limits, and any condition on time in this plan, get no second go.

## Known before the plan

- **A gap in both, not new:** a file name directly before a closing backtick (`` cd x`rm ~/.claude/rules/y.md` && ... ``) is not seen, with a plain folder neither. 3 of 252 losing commands per folder. The judge knows these three by name.

## Not covered

- In PowerShell a save with doubled quotes in an option (`--remove 'say ''x'' > ...'`) is refused when its text names such a command, from any folder, as before.
- A call of the PowerShell tool on Windows **with** Git Bash is still looked at whole: there a save behind `cd` can still be refused.
- Sessions with a real model: not run. Old zsh or fish as the shell of a session: not run.
- Whether Claude writes such commands often was not measured.
