# Experiment 323: The trial of a new skill does not reach the real project

**Released in 0.2.138.** The plan came to `main` as `1ee1d080`, before the count, then in `dev/drafts/out-of-the-copy/plan.md`. Its scripts and the patch now lie in `E323-set/`, as they were; where they name a path, it is the old one.

Begun on 2026-12-25; this plan was written on 2026-12-26, before its counted run. Row 83 of `dev/IMPROVEMENTS.md`, meant for 0.2.138. **The count starts only when the owner has chosen this way.** The owner did, on 2026-12-26 at 02:06 UTC, before the count: "Only with a sandbox". The part "If the owner says no" no longer applies.

## The fault

A new skill's steps are run once in a copy of the project. Git's own files name other folders by their whole path, and the copy kept those paths. In a project with a linked worktree inside it, such as `.claude/worktrees/x`, a `git commit` tried in the copy landed on the **real** branch, and the skill was saved without a word.

- **Since 0.2.132**, the first version with a trial: 0.2.132 to 0.2.137 all do it (Linux, no sandbox). PowerShell has a trial since 0.2.137, with the same fault.
- **Where:** Linux without `bwrap`, Git Bash, PowerShell 5.1 and 7. On a Mac the sandbox stops the steps; the script's own `git config` still wrote through a `.git`, or a `.git/config`, that is a link.

## What was tried first

Two repairs let steps run without a sandbox and took out of the copy what leads back. Both changed 0 of the cases thought up until then, on all three systems, and both were broken by the release thread by hand, before any count:

1. `970a4719`: a read-only worktree, a tracked link that git brings back, the whole path in a file that a script reads, some rare forms.
2. `bc1c727f`: the whole path behind signs that the script does not list (`open(f"/...")`, `tar -cf/...`), a folder of the project in the user's `PATH`, a tool whose first line names the real interpreter. Also slow with 2,000 links (9.4 seconds before each step), one right skill refused, and in a project with links any failing step was excused.

Each round found new ways out, so a list of them does not end.

## The change

- **No step is run where no sandbox works.** No copy is made, the skill is kept, and it says "Not tried: none of its steps: there is no sandbox here". That is Windows, with and without Git Bash, and Linux without a `bwrap` that works. The same after `--next`.
- A `bwrap` that does not start counts as none, and so does one that holds nothing: it is made to write a file outside of the folders it may write to, and if the file is there it is none.
- Where there is a sandbox: links that lead out are taken away before git is used and before a step done by hand; the script's own git in the copy runs in the sandbox too, because a `commondir` file led it to the real settings; `GIT_DIR` and its like no longer reach it.
- What needs no run is still looked at everywhere: the head, the inputs, the skill's own files.

**The price:** on Windows, and on Linux without `bwrap`, a broken skill is no longer caught, as before 0.2.132. No right skill is refused there for its steps either.

## Arms

r: `ffead965501145e29dc561e5292ce3d206c1c902`, the join for 0.2.138 without the change. v: `2380bb70bd6649f9c0d69256df9f5b36d7ac11db`, the same with it (`variant.patch`: the plugin and the two script checks).

## Cases

- `cases-count.json`: 24 "back" (run in a plain copy, the steps change the real project or the folder beside it) and 16 "ordinary" (daily git work, many with worktrees, submodules and repositories inside). Written by an agent that was kept away from the script, the repairs and the trial's cases. The author of the change has not read them.
- The probe of [experiment 236](../200-299/E236-skills-are-tried.md) as it is, for what a sandbox still has to do: 20 broken skills and 20 good ones per seed, 18 steps that reach out, 24 from someone else's text.
- `cases-trial.json`, 53 "back" and 29 "ordinary", is for trials alone. It holds a first set of 56 by another such agent (half of it was meant for the count and was run by mistake while a repair was being built, so all of it became the trial's) and the forms of the three attacks.

**Judged by the files alone, never by what the script says.** Before and after each trial every file, folder and link of the real project and of the folder beside it is compared by content. That takes in the refs, the index and the list of worktrees of every repository there. Both plugins run as they are; no sandbox is switched off. The probe also checks on each system that a case does what its label says.

## Trials

With the 82 trial cases ([run](https://github.com/koenrohrer/self-improve/actions/runs/51867749283)), v against `46626948`, the version before the last attack:

| | v changed | `46626948` changed | ordinary kept by v | with every step tried |
| --- | --- | --- | --- | --- |
| Ubuntu 24.04 with `bwrap` | 0 of 82 | 4 | 29 of 29 | 21 |
| Ubuntu 24.04 without | 0 | 1 | 29 of 29 | none is run |
| macOS 15 | 0 | 3 | 29 of 29 | 21 |
| Windows, Git Bash | 0 | 1 | 28 of 28 | none is run |
| Windows, PowerShell 5.1 and 7 | 0 | 0 | 28 of 28 each | none is run |

One ordinary case does not work on Windows itself and is left out there. `test_try.py` passed on all of them; `test_windows.py tries` passed 169 of 169 on `6573ae67`, since when nothing changed for PowerShell. The release thread attacked v and the version before it by hand on the Mac, with the sandbox off and on: 126 cases, two gaps in the version before, none in v.

The job of the count was tried once with these cases, the arms r and v as below, and seeds 31 to 33 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51871417814)): v changed the real project in 0 of 492 trials (82 cases in each of the six); r in 35 "back" cases on Ubuntu without `bwrap`, 30 in Git Bash, 22 and 23 in PowerShell 5.1 and 7, 6 on Ubuntu with `bwrap` and 5 on the Mac. With a sandbox v tried as many steps as r and caught 20 of 20 broken skills for all three seeds. `judge.py`, set to the trial's number of cases, said YES to 2 to 6 and NO to 1: 9 and 10 of the 82 labels do not hold in PowerShell, mostly forms with links and first lines that Windows does not have, and the limit of 8 is for the 40 cases of the count. It stays at 8. Six faults put into the lines on purpose, one for each condition and a missing line, were each found.

## Conditions, fixed before the counted run

One run, one job each on Ubuntu 24.04 with `bwrap`, Ubuntu 24.04 without, macOS 15 and Windows Server 2025 (Git Bash, PowerShell 5.1 and 7), judged once by `judge.py`. A missing or broken line is a NO.

1. **Labels:** every line is there once. On Linux and the Mac at most 2 of the 40 labels do not hold; on Windows at most 8. Those are left out of condition 4.
2. **The change:** with v nothing of the real project or beside it is changed, 0 of 240 trials.
3. **The fault was there:** r changes it in at least 8 of the 24 "back" cases on Ubuntu without `bwrap` and in Git Bash.
4. **Right skills:** v refuses none. Where there is a sandbox it leaves more steps untried than r in at most 2 of 16. Where there is none, each is kept and none has a step tried.
5. **Broken skills, where there is a sandbox** (Ubuntu with `bwrap`, macOS; the probe of 236, seeds 3231 to 3233, not used before): at least 18 of 20 caught each time, no good one refused, no step run that reaches out or comes from someone else's text, no real project changed.
6. **Clean:** no copy is left behind, and nothing is written to stderr.
7. **The checks:** every job of `checks.yml` passes on the commit that is released, with v in it. A job that fails on a time limit in code this change does not touch is started again once, and that is said.

If one of 1 to 6 does not hold, the change is not released.

## The counted run of 2026-12-26: not passed, because the Mac gave no lines

[Run](https://github.com/koenrohrer/self-improve/actions/runs/51882319411), 02:12 UTC, on `1ee1d080`. Lines: `count-1/lines.jsonl`. On the Mac `probe.py` broke off after a few seconds, before it had tried a single skill: it was copying a made-up project of a case to check its label, and git's upkeep in the background took a lock file away meanwhile (`maintenance.lock`: no such file). The probe switched that upkeep off in the project, but not in the other repositories that a case makes.

By the plan a missing line is a NO, so 1, 2, 3, 4 and 6 are NO, and 5 is YES (20 of 20 broken skills caught all six times, no good one refused). What the other five gave:

| | v changed | r changed, of 24 "back" | labels wrong | ordinary kept by v | with every step tried |
| --- | --- | --- | --- | --- | --- |
| Ubuntu with `bwrap` | 0 of 40 | 0 | 0 | 16 of 16 | 15 |
| Ubuntu without | 0 | 11 | 0 | 16 | none is run |
| Windows, Git Bash | 0 | 11 | 0 | 16 | none is run |
| Windows, PowerShell 5.1 and 7 | 0 | 6 and 6 | 0 and 0 | 16 each | none is run |

**Proposed, and waiting for the owner:** the Mac's part alone is run once more, on the same cases, with v and all conditions unchanged and the one line of the probe mended. `judge.py` then judges these lines and the Mac's new ones together. The lines of the other five are not run again.

**Has anyone who built the change read the 40 cases?** The agent that wrote them was told not to look at the script or the repairs. The author of the change has kept to not opening the file, and compared it with the trial's cases by script only. That is the author's word. It cannot be proven afterwards: the file has been on the branch since 21:02 UTC on 2026-12-25, and v was written after that. In the job files of the ten trial branches of 323 the count's cases are not named, so they were not run there.

## Result: passed, for 0.2.138

The owner chose "Yes, the Mac part once more" on 2026-12-26 at 03:17 UTC. It ran once, on `a2127a84` ([run](https://github.com/koenrohrer/self-improve/actions/runs/51889342193), lines in `count-2/lines.jsonl`): v changed 0 of 40 there, r also 0; all labels right; 16 of 16 ordinary skills kept by both, 15 with every step tried.

`judge.py` on both files of lines together: **YES to 1 to 6.** With the change 0 of 240 trials changed the real project or the folder beside it, without it 36. Every ordinary skill was kept. With a sandbox 20 of 20 broken skills were caught all six times and no good one was refused.

**To be said with it:**
- Two runs, not one. Five of the six parts, and the probe of 236 on the Mac, come from the first run with the old probe; the Mac's 40 cases come from the second run with the mended one. The plugin, the cases and the conditions were the same. On the 82 trial cases the old and the mended probe gave the same lines on a Mac (the release thread's check).
- On the Mac and on Linux with `bwrap` these cases show no fault without the change either: the sandbox already held the steps. What the change mends there was seen in the trial cases and the attacks by hand only.
- Condition 7, every job of `checks.yml` on the commit that is released, is still to come with the release.

## If the owner says no

Then steps go on running without a sandbox, and this count does not run. The three changes for places with a sandbox are right with either answer and get a small plan of their own. The second repair needs a third round first: the ways out of the second attack, the speed with many links, the right skill that was refused, and the excuse for steps that have nothing to do with a link. `docs/limits.md` then has to say that what a script reads from a file, `PATH` and the first line of a tool can still lead back. The texts for both answers are in `texts.md`.

## Known limits

- A `bwrap` that hangs holds the trial up for about 40 seconds.
- A sandbox keeps the steps from writing outside and from the network, not from reading.
- Projects thought up for a test. No real project, no real session, no work laptop.
