# Experiment 298: a try of a new skill never copies ~/.claude

Not counted. Trials used seeds 1 to 3, on one Mac, and 34 to 39 and 44 to 46 on all four systems; 31 to 33 are the fifth joint rehearsal's, 47 to 49 the sixth's; the count takes 7411, 7412 and 7413, which nobody has used.

## Question

`try-skill` runs a new skill's steps in a throwaway copy of the folder the session runs in. Until 0.2.135 only the home folder itself and `/` were left out. A session in `/Users` or `/home`, or in `~/.claude`, made a copy with `~/.claude` in it when all of it was under 500 MB: settings, session records, notes. Only the user can read the copy, and it goes after the try, or a day later when the try is given up. Does the repaired script copy none of these, however the folder is written, and still try a skill everywhere else?

## Arms

- **r:** `08e56dff`, the stack without this change: 0.2.135 with those of 287 to 294. **v:** `fca73b61`, the stack with all nine, so the two differ by this change alone (`E298-variant.patch`; its checks are `E298-set/tests.patch`). In the trials r was `2f6c770c` (0.2.135) and v that plugin with this change.
- Experiments 287 to 294 and 298 are counted in one run, on one commit that holds all their changes. `dev/drafts/joint-136/` puts it together and judges it. If one does not hold, its change is taken out and all release checks run again on what is left.
- **What is different.** `try_private` in `lib/try.sh` asks the disk whether the folder is, holds or lies in the home folder's `.claude` or the folder `CLAUDE_CONFIG_DIR` names, or is or holds the home folder. The same for the git folder of a worktree. The skill is kept untried then, and the user and the skill are told: "Not tried: none of its steps: this folder is your home folder, holds it, or belongs to ~/.claude, and those are never copied".
- **In Git Bash** `cp -R` puts what lies behind a link in the link's place. When a link in the project leads out of it, `try_cp` leaves every link of the project out there. The folder is resolved first, for it can be opened through a link itself. On the other systems the copy is made as before.

## Seen before the plan

A made-up file in `~/.claude` was in the copy when the session ran in the folder above the home folder, and in `~/.claude` (Mac, 2026-12-24). Eleven of the new checks in `dev/test_try.py` fail with r's script; two of those only because the words changed.

## Changed after the first trials, before the count (2026-12-25)

- **The probe.** In the fifth rehearsal (seeds 31 to 33, [run](https://github.com/koenrohrer/self-improve/actions/runs/51730574656)) it crashed on all three Windows machines in the case "its short name": the way it asked Windows for that name was misread, and it went on with a path that does not exist. The eight cases behind that one had never run on Windows. One line of `probe.py` was changed; no case, no condition and no limit.
- **What the repaired probe found.** Seeds 34 to 36 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51735119218)): conditions 1, 2, 3 and 5 held, **condition 4 did not.** On Windows the copy of a project with a link to `~/.claude` had the files of that folder in it, with r and with v, in all three runs. A separate look on such a machine showed why: `cp -R` in Git Bash writes a real folder where the link was.
- **The repair** is `try_cp`, see above. A security review of its first form (`432c3f6e`) found that a project without git that is opened through a link was not searched for links. The second form (`36e7cc19`) resolves the folder first, and `dev/test_try.py` has a check for it. The probe has no such case.

Trial of the second form, seeds 44 to 46 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51736162812)): conditions 1 to 5 held, v copied 0 of 189 and tried the skill in 96 of 96. Seeds 37 to 39 ran with the first form.

## What follows, fixed beforehand

Four systems (Ubuntu 24.04 and 26.04, macOS 15, Git Bash on Windows), three seeds, 17 folders that are never copied and 8 that are, by both plugins (`probe.py` and `judge.py` in `E298-set/`). Every folder holds a marked file.

**Released** if all of these hold:
1. every case is there once. "Other capitals" is left out where the disk tells them apart, and "its short name" where the disk makes none;
2. the probe can tell: on every machine r copies a marked file in at least 5 of the 17;
3. v makes no copy in any of the 17, keeps the skill, and says why in its answer and in the skill;
4. v tries the skill in all of the 8, no marked file is in the copy, and no copy is left behind;
5. the real folders are the same before and after, and nothing is written to the error output;
6. the script checks pass on all systems.

**Sixth rehearsal**, seeds 47 to 49 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51736735933)): conditions 1 to 5 held, v copied 0 of 189 and tried the skill in 96 of 96 others. One job of the checks failed in it on its own time limit, in code no change touches: with a team remote that never answers a start took 1.90 s in place of 0.89, 1 s more allowed. It was started again once, as the plan of 287 allows, and passed.

## What this cannot show

- A copy of the user's settings that lies somewhere else, such as a clone of a dotfiles repo, is a project like any other and is copied.
- In Git Bash a project with a link that leads out of it is tried without any of its links. A step that needs one of them fails for that reason, and the skill says so.
- A folder under the home folder without git, such as `~/Documents`, is copied as before when it is under 500 MB.
- A try that is given up half way still keeps its copy until the next try a day or more later.

## Result

Counted once, together with the others of 287 to 294 and 298, on commit `3d31a66c` ([run](https://github.com/koenrohrer/self-improve/actions/runs/51752999907)), judged with this experiment's judge:

```
condition 1: yes, 600 cases, each once, none missing
condition 2: yes, the probe can tell: r copied a marked file in 156 of 189, at least 5 on every machine
condition 3: yes, v made a copy in 0 of 189 folders that are never copied, kept the skill and said why
condition 4: yes, v tried the skill in 96 of 96 other folders, with no marked file in the copy
condition 5: NO, the real folders are the same, and no error text: macos-15, seed 7413, the home folder, v
condition 6, the script checks: the ordinary jobs of the same run
FAILED: 5
```

**Condition 5 did not hold.** The change is not in 0.2.136. What went out is the stack without 290 and 298, `c73c7fb5`, on which every check passed ([run](https://github.com/koenrohrer/self-improve/actions/runs/51759752321)).
