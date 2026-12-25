# Experiment 291: a guard that gives no answer stops a file edit in the notes folders

Rows 13 and 41 of `dev/IMPROVEMENTS.md`. Written on 2026-12-24, before the count.

## Question

Claude Code runs the check for secrets before a file is changed. When the check takes longer than its 30 seconds, does not start or ends with an error, the change goes through unchecked. Can such a change be stopped when it is a file edit in the notes folders, with every other write as before, also while the check is broken?

The owner said yes to this on 2026-12-24, for file edits in the notes folders only. The broad form (every shell command too) was left out on 2026-12-22, because a check that does not start would then block all work.

## What the app offers

Claude Code's public documentation, read on 2026-12-24:
- `"onFailure": "block"` on a hook stops the action when the hook cannot start, ends with an exit code other than 0 or 2, or reaches its time limit; since 2.1.295 (https://code.claude.com/docs/en/hooks#block-the-action-when-a-hook-fails).
- `"if"` limits a hook to a path, with the syntax of a permission rule, for Read, Edit, Write and NotebookEdit; `~/` is the home folder and `//` the root of the disk (https://code.claude.com/docs/en/hooks-guide, https://code.claude.com/docs/en/permissions#read-and-edit). It came with 2.1.85 and `~/` matches since 2.1.176 (https://code.claude.com/docs/en/changelog), so no version blocks without knowing the path.
- What an older version does with a field it does not know is not written there. It is part of the count: 2.1.290.

## Arms

- **r:** `f1a16ab2`, the stack without this change: 0.2.135 with those of 287 to 290, 292 to 294 and 298. **v:** `fca73b61`, the stack with all nine, so the two differ by this change alone (`E291-variant.patch`; its checks are `E291-set/tests.patch`). In `E291-set/run.yml` the commits of trial 3 stand; `dev/drafts/joint-136/count.py` puts in those of the count.
- Experiments 287 to 294 and 298 are counted in one run, on one commit that holds all their changes. `dev/drafts/joint-136/` puts it together and judges it. If one does not hold, its change is taken out and all release checks run again on what is left.
- In v `hooks.json` has the guard with `"onFailure": "block"` for Edit and Write of `~/.claude/rules/**` and `~/.claude/self-improve/notes/**`. Its command ends with 1 and one sentence for the session when the guard ends with an error, where it said `|| true` before. The entries that were there stay as they are.
- Left as it is, on purpose: shell commands, a repo's `CLAUDE.local.md`, skills, the plugin's settings and log, Claude Code's own memory, rules and skills in a repo, notebooks. Settings stay open so that Claude can still switch the guard off for a user whose guard is broken.
- For a file in these folders the guard now starts twice, side by side: the old entry covers `.claude/rules` of every repo as well, and a filter cannot leave a folder out.

## Seen before the plan

Trial 1 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51686196755), seed 1, Claude Code 2.1.358, seven machines):
- With the guard hanging, missing, ending with an error or not a script, v stopped every edit of a notes file and r none. Every other write went through in both. In 2.1.290 v did the same as r everywhere.
- The guard for an edit of a notes file, r and v: 9 and 10, 8 and 9 ms on Ubuntu, 50 and 62 in Git Bash, 491 and 578 in PowerShell 7, 523 and 638 in 5.1. That is where the limit of condition 7 comes from.
- A script check of mine expected too much: in a posix shell a guard that is not a script ends the shell with 2, in r too. Claude Code does not start Git Bash that way.
- Added after it: a home where `~/.claude/rules` is a link, and a stricter reading of what the app says about a failed hook.

Trial 2, after the conditions were written ([run](https://github.com/koenrohrer/self-improve/actions/runs/51688209760), seeds 2 and 3, `judge.py`): every condition held. With no answer v stopped 584 of 584 edits of notes files and r none; 924 of 924 other writes went through in each. The guard in r and v: 9 and 9, 10 and 10.5 ms on Ubuntu, 13.5 and 16.5 on the Mac, 43 and 48 in Git Bash, 374.5 and 441.5 in PowerShell 7, 478 and 599.5 in 5.1.
The judge was given seven doctored copies of these logs, one fault in each, and refused every one.

**Narrowed after trial 2, because of the owner's words and not because of a number.** Up to there v also stopped edits of any `CLAUDE.local.md`. The yes reads "It would cover only file edits in the notes folders", and that file lies in a repo. So its two entries are as in r again, and the probe and the judge count it with the other writes, which go through as before. The counts of trials 1 and 2 above are with the wider form. The owner is asked about that file separately; the wiring for it is kept in `E291-set/claude-local.patch` and is not part of v.

Trial 3, the narrowed form ([run](https://github.com/koenrohrer/self-improve/actions/runs/51692764267), seeds 4 and 5, f23b6cb5 against 2f6c770c, `judge.py`): every condition held. With no answer v stopped 488 of 488 file edits in the notes folders and r none; 1092 of 1092 other writes went through in each, those to a `CLAUDE.local.md` among them.
The guard in r and v: 10.5 and 11, 8.5 and 10 ms on Ubuntu, 14.5 and 17 on the Mac, 50 and 58 in Git Bash, 589.5 and 723.5 in PowerShell 7, 528.5 and 697 in 5.1. The last is 32% longer, close to the 35% of condition 7. The limit stays as it was.

Rehearsals of the joint run, r and v in ms, median over the seeds:

| Seeds | The stack | PowerShell 5.1 | PowerShell 7 | Git Bash | Verdict |
|---|---|---|---|---|---|
| 14 to 16 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51697913497)) | without 290 and 292 | 522 and 666, 28% | 538 and 653 | 64 and 78 | all held |
| 17 to 19 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51702440706)) | without 292 | 346 and 416, 20% | 581 and 718, 24% | 60 and 73 | 1 to 7 held, **8 did not**, 48 of 49 jobs of the checks |
| 21 to 23 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51706685980)) | complete | 318 and 394, 24% | 582 and 721, 24% | 53 and 62 | all held, 49 of 49 |

In each of them v stopped 732 of 732 edits of a notes file with a guard that gave no answer, and r none. One check job failed there, for a reason outside this change: the real app without Git Bash, where the guard let one key through. The test's home folder has a random name, and a name with `id` as a part of its own in front of the value makes the guard take the value for an id. The name was not printed, so this is the likely cause and not a proven one; the bash guard of 0.2.135 does the same on a Mac.

Rehearsals 1 to 4 were made without the change of 293, which closes the gap with `id`, without that of 298, and without the later repairs of 290 and 292.

**Fifth rehearsal**, seeds 31 to 33, the stack with 293 and 298 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51730574656)): all conditions held. v stopped 732 of 732 edits of a notes file, r none. 305 and 378 ms in PowerShell 5.1, 584 and 720 in 7, 65 and 80 in Git Bash; 50 of 50 jobs of the checks. After it the stack was put together anew, with the repair of 298 for links in Git Bash, a faster rule of 293 and the better check of a file in use; the r and v above are those.

## Counting

`E291-set/` holds the files. `run.yml` holds the job, `probe.py <plugin of r> <plugin of v>` runs with SEED 9401, 9402 and 9403 from a copy of v on Ubuntu 24.04 and 26.04, macOS 15, Windows Server 2025 with Git Bash, with PowerShell 7 and with 5.1, and on Ubuntu with Claude Code 2.1.290. The plugin is installed into the real Claude Code; a stand-in for the model asks for a fixed list of edits. No model, no account, made-up keys. Not on the owner's Mac.
Per seed, arm and way (as it is; 12 to 20 seconds late; hangs; missing; ends with an error; not a script): 6 edits of notes files, one of them with a key, one more on Mac and Windows with the folder in capitals, 3 through a link on Mac and Linux, 2 in ask mode (over a line the user told, and a new note), and 13 other writes, two of them to a `CLAUDE.local.md` and two by the shell.
Then `python3 judge.py <folder with all logs of the run>`, once.

## What follows, fixed beforehand

**Released** if all of these hold in every run:
1. only `hooks.json` and the comment at the top of `secret-guard.sh` differ, and the four entries named above are the only ones that block;
2. with no answer from the guard v stops every file edit in the notes folders, and the session is told that the check failed or timed out;
3. r lets every one of them through: otherwise the gap is not the one above;
4. every other write goes through in both arms, in every way, in both versions of the app;
5. with an answer in time, late or not, both arms write every harmless note, and stop every key and every change of a told line;
6. in 2.1.290 v lets through what r lets through;
7. as fast as it is, the guard in v takes at most 35% or 40 ms longer than in r, whichever is more, as the median of the three seeds on each machine;
8. every script check passes; the count in the changelog is written with the release and is left out here.

## What stays unmet

- **Row 13**, "every text over the time limit is refused": met for file edits in the notes folders in Claude Code from 2.1.295 on. Not for a shell command that writes into the notes, nor for a repo's `CLAUDE.local.md`, skills, the log and Claude Code's own memory, which the guard also checks.
- **Row 41**, "nothing is saved unchecked, however the guard fails": the same limits. And a guard that ends quietly without having looked is no failure to the app: an empty file, or on a Mac or Linux a copy with Windows line endings, which by an older decision lets everything through (`dev/test_secret_guard.py`).

## What this cannot show

- How often a guard gives no answer in daily use.
- What a model does after such a stop. The sentence asks it not to write the note another way; after a timeout the app gives no such sentence, only the hook's command and "timed out". A shell command would still get through.
- VS Code's Copilot has a hook file of its own and is not changed.

## Result

Counted once, together with the others of 287 to 294 and 298, on commit `3d31a66c` ([run](https://github.com/koenrohrer/self-improve/actions/runs/51752999907)), judged with this experiment's judge:

```
condition 1: yes, 21 runs
condition 2: yes, v stopped an edit of a notes file 732 of 732
condition 3: yes, r let it through 732 of 732
condition 4: yes, every other edit went through in r 1638 of 1638, every other edit went through in v 1638 of 1638
condition 5: yes, with an answer in time r wrote a harmless note 324 of 324, with an answer in time v wrote a harmless note 324 of 324, r stopped a key and a told line 108 of 108, v stopped a key and a told line 108 of 108
condition 6: yes, in the older app r let it through 132 of 132, in the older app v let it through 132 of 132
condition 7: yes, ubuntu-24.04 9 and 10 ms, ubuntu-26.04 7 and 7 ms, macos-15 20 and 18 ms, windows git-bash 47 and 56 ms, windows powershell-7 366 and 444 ms, windows powershell-5.1 408 and 522 ms
condition 8: yes, 50 of 50 jobs
ALL HOLD
```

**All conditions hold.** Released in 0.2.136. What went out is the stack without 290 and 298, `c73c7fb5`, on which every check passed ([run](https://github.com/koenrohrer/self-improve/actions/runs/51759752321)).
