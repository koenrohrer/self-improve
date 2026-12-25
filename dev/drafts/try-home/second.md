# Experiment 303, planned: a try of a new skill never copies ~/.claude, second attempt

Written on 2026-12-25, before its trial. Nothing here is counted.

**Why again.** Experiment 298 was counted once, in run 51752999907, and is a NO: nothing was copied in any of 189 cases, but on one Mac (seed 7413, "the home folder") the made-up folders were not the same afterwards (condition 5). So its change stayed out of 0.2.136.

**What it was.** The probe makes a small project with `git commit`. Git starts its own upkeep behind a commit and does not wait for it, and that puts `.git/objects/maintenance.lock` there for a moment. The probe compares the folders before and after. On a GitHub Mac with git 2.56.1 a folder changed by itself in 82 of 300 tries, only by that file, and in 0 of 300 with the upkeep off; on Ubuntu 26.04 in 0 of 300 (run 51761301159). The log of the count does not name the file that differed, so this is the likely cause and not a proven one.

**What is different now.** Only the probe: its own git runs without upkeep, and when something differs the line names the files. No case, condition or limit changed. The plugin's change is that of 298, now with `lib/try.sh` as the join has it (296 changed how large projects are copied) and the same rule in PowerShell.

**Arms.** r: the released 0.2.136. v: the join, its commit named here before the count.

**Conditions:** 1 to 6 of `plan.md`, unchanged, judged by `judge.py`. If one fails, the change stays out again, with what in 296 needs it (`try_cp`, `try_private`).

**Seeds.** Trials 51 to 53; the count 7441, 7442 and 7443, which nobody has used.

**Before the plan was written:** seed 51 on Linux: v made no copy in 15 of 15 and tried the skill in 8 of 8; r copied a marked file in 12 of 15; the real folders were the same in every case.
