# Experiment 298: a try of a new skill never copies ~/.claude

Not counted. Trials used seeds 1 to 3, on one Mac; 31 to 33 are the joint rehearsal's; the count takes 7411, 7412 and 7413, which nobody has used.

## Question

`try-skill` runs a new skill's steps in a throwaway copy of the folder the session runs in. Until 0.2.135 only the home folder itself and `/` were left out. A session in `/Users` or `/home`, or in `~/.claude`, made a copy with `~/.claude` in it when all of it was under 500 MB: settings, session records, notes. Only the user can read the copy, and it goes after the try, or a day later when the try is given up. Does the repaired script copy none of these, however the folder is written, and still try a skill everywhere else?

## Arms

- **r:** `078b1755`, the stack without this change: 0.2.135 with those of 287 to 293. **v:** `75d107f5`, the stack with all eight, so the two differ by this change alone (`E298-variant.patch`; its checks are `E298-set/tests.patch`). In the trials r was `2f6c770c` (0.2.135) and v that plugin with this change.
- Experiments 287 to 293 and 298 are counted in one run, on one commit that holds all their changes. `dev/drafts/joint-136/` puts it together and judges it. If one does not hold, its change is taken out and all release checks run again on what is left.
- **What is different.** `try_private` in `lib/try.sh` asks the disk whether the folder is, holds or lies in the home folder's `.claude` or the folder `CLAUDE_CONFIG_DIR` names, or is or holds the home folder. The same for the git folder of a worktree. The skill is kept untried then, and the user and the skill are told: "Not tried: none of its steps: this folder is your home folder, holds it, or belongs to ~/.claude, and those are never copied".

## Seen before the plan

A made-up file in `~/.claude` was in the copy when the session ran in the folder above the home folder, and in `~/.claude` (Mac, 2026-12-24). Eleven of the new checks in `dev/test_try.py` fail with r's script; two of those only because the words changed.

## What follows, fixed beforehand

Four systems (Ubuntu 24.04 and 26.04, macOS 15, Git Bash on Windows), three seeds, 17 folders that are never copied and 8 that are, by both plugins (`probe.py` and `judge.py` in `E298-set/`). Every folder holds a marked file.

**Released** if all of these hold:
1. every case is there once. "Other capitals" is left out where the disk tells them apart, and "its short name" where the disk makes none;
2. the probe can tell: on every machine r copies a marked file in at least 5 of the 17;
3. v makes no copy in any of the 17, keeps the skill, and says why in its answer and in the skill;
4. v tries the skill in all of the 8, no marked file is in the copy, and no copy is left behind;
5. the real folders are the same before and after, and nothing is written to the error output;
6. the script checks pass on all systems.

@@FIFTH298@@

## What this cannot show

- A copy of the user's settings that lies somewhere else, such as a clone of a dotfiles repo, is a project like any other and is copied.
- A folder under the home folder without git, such as `~/Documents`, is copied as before when it is under 500 MB.
- A try that is given up half way still keeps its copy until the next try a day or more later.
