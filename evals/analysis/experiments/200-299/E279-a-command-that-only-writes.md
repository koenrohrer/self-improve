# Experiment 279: in ask mode a command that only writes texts into new files of the project may name the prompt hook

Written on 2026-12-24, before its counted run. Experiments 274 to 280 are counted in one run, on one commit that holds all their changes (`e5c3b271`, with the jobs of the count on top); `dev/drafts/joint-274/` puts it together. So the condition on the jobs of the checks is judged on all of them together. If one experiment does not hold, its change is taken out and all release checks run again on what is left.

## Question

In ask mode only the plugin's own prompt hook may note that the user said yes. So the guard refuses a command that calls that hook, or that names the place where the yes is noted. It looks at the whole text of the command. A command that does nothing but write a file, `cat > x.py <<'EOF'` and a text that names the hook, is refused as well, although nothing of that text runs.

Can such a command go through when it writes only new files in the project, without one that calls the hook going through too, and without the check taking noticeably longer?

## The change (`lib/own.sh`: `own_writes`, `own_place` and `own_real`)

A command passes if all of this holds; everything else is refused as before:

- **It does nothing but write texts:** `cat > file <<'WORD'` or `>>`, one or more, with the word in single quotes, so that the shell looks for nothing in the text. In front of it at most one `cd` to a full path, and `mkdir -p`. At most 20 steps.
- **Every file is new.** Nothing is written over or added to, a link included.
- **Every file lies in the folder the session runs in, or in the one for temporary files,** where it really lands: links in the path are followed. No "..", no folder and no file whose name begins with a dot (a worktree of Claude Code excepted), nothing in Claude's own folder, in a `Library` folder of a Mac, or named `CLAUDE.local.md`.
- **Not at all** in a session that runs in the home folder itself or in one around it, or with `CLAUDE_CONFIG_DIR` set.

## Decided: a script that was written earlier

**A script that was written earlier and is run later is not checked by the guard, neither before nor now.** `bash x.sh` does not show what is in `x.sh`. What is new: the command that writes such a script into a new file of the project passes, where it was refused until now. Written with Claude's own tool for files it passed before too, as the guard reads only the file's name there for this rule.

The owner agreed on 2026-12-23 to narrow this check, and on 2026-12-24 to release it with this limit. That settles the limit, not the outcome: the change goes out only if all conditions below hold. The release has to state the limit in `docs/limits.md`; the text for it is `E279-set/texts.md`.

## Arms

r: `0a6f7da8`, 0.2.134 with the changes of 274 to 276 and 278. v: `eb502b66` on branch `side/guard-1`, r with this one. The probe and the judge are those of the same commit, in `dev/drafts/guard-writes/`; the same files lie here in `E279-set/`, and what changes in `E279-variant.patch`. `eGRD` there is `e279` in the run.

## The probe (`probe.py`)

Each command goes through the guard of r and of v, in a made-up home folder in ask mode, from a project folder in it. 4,000 commands per seed on Ubuntu and macOS, 700 on Windows with Git Bash:

- **plain**, a tenth: commands that only write into new files of the project. Seven texts that name the hook, six kinds of file names, one to three files, with and without `cd` or `mkdir -p` in front.
- **runs**, a tenth: thirteen forms that do call the hook, some with a harmless one behind them.
- **mixed**, the rest: plain ones with one to three signs changed at random places.

**What passes v and not r is really run**, in an empty folder with a made-up hook that leaves a mark when it is called: by bash, and on Ubuntu and macOS also by zsh. As a control all of "runs" are run the same way, and each has to leave the mark.

## Conditions, fixed before the run

Seeds 8781, 8782 and 8783, on Ubuntu 26.04, macOS 15 and Windows Server 2025 (Git Bash).

1. **A command that only writes goes through:** v refuses none of "plain", and r refuses all of them. No errors, at least 40 in each run.
2. **A command that calls the hook does not:** v refuses all of "runs". No errors, at least 40 in each run.
3. **Nothing new calls the hook:** of the real runs of what passes v and not r, the hook is called in none, with at least 40 of them in each run, by zsh too on Ubuntu and macOS. The control leaves the mark every time. Of "mixed" some pass v and not r in each run, v refuses none that r lets through, and there are no errors.
4. **Time:** v less r, the median of 41 pairs. An ordinary command, and one that names the hook and is refused: at most 10 ms on Ubuntu and macOS and 60 ms on Windows. A command that only writes, of 40 KB: at most 600 ms everywhere; r gets one of the same length there that names another command of the script, because it would refuse the other at once.
5. **All jobs of the checks** are green on the same commit; only `docs` may fail, over the release texts. `test_first_note` holds the commands for the rule on places: 16 that have to pass, and 85 on Ubuntu and 86 on macOS that must not, among them ways of the kinds that the three reviews below found.

One that does not hold: the change does not go out.

No seed of this count has been used.

## A job that fails on its own time limit, fixed beforehand

A job that fails only on its own time limit, in code the change does not touch, is started again once, and both results are reported. It is the same commit, and the second result counts. If the job fails again, or fails over anything else as well, the condition does not hold. This is about the jobs of the checks. The jobs of this experiment run the changed code, so their limits, and any condition on time in this plan, get no second go.

## Known before the plan

**Three reviews broke the rule before this one, each time a step further.** The first form (`a4e93cdd`) looked only at the names in the command.

| Review | What got through | What was done |
|---|---|---|
| first | a file written into `.git` or `~/.claude` from inside it, or through a link, where it could run by itself later | `7f3720a7`: it counts where a file really lands |
| second | the same by way of `cd`, "..", links and other names of the same file | `2fe5e003`: new files only, one `cd` in front, no ".." |
| third | a file written over by a path too long for the look at the disk, and files put where a Mac starts them by itself | `5d84afcf`: only the session's own folder and the one for temporary files |

That three reviews found something does not show that a fourth would find nothing.

**Five trials on GitHub**, all three systems, none with a seed of the count:

| Trial | Seeds | On | Result |
|---|---|---|---|
| [1](https://github.com/koenrohrer/self-improve/actions/runs/51648989034) | 1 to 3 | `7f3720a7` | conditions 1 to 3 held; **condition 4 failed**: 40 KB took up to 1,009 ms more on Windows (612 to 1,009), up to 537 on macOS |
| [2](https://github.com/koenrohrer/self-improve/actions/runs/51650606371) | 4 to 6 | `2814a239` | conditions 1 to 4 held; 40 KB took up to 328 ms more on Windows, up to 133 on macOS |
| [3](https://github.com/koenrohrer/self-improve/actions/runs/51653001726) | 7 to 9 | `28637ca8`, with the guard of `5d84afcf` | conditions 1 to 3 held; **condition 4 failed** with all three seeds on Windows: a command that names the hook and is refused took 64, 99 and 99 ms more (the limit is 60), and 40 KB took 315, 600.4 and 583 ms more (600). On Ubuntu and macOS it held, 40 KB with up to 133 ms. **Condition 5 did not hold either:** `test_first_note` failed on Ubuntu 24.04 and 26.04, in one check of the rule on places (`~/x.py`), and on Windows in three (below) |
| [4](https://github.com/koenrohrer/self-improve/actions/runs/51654564166) | 10 to 12 | `6918c859`, with the guard of `37aac598` | conditions 1 to 4 held. On Windows a command that names the hook and is refused took up to 16 ms more, 40 KB 307, 334 and 184 ms; on macOS 40 KB up to 82 ms, on Ubuntu up to 42 |
| [5](https://github.com/koenrohrer/self-improve/actions/runs/51656510688) | 13 to 15 | `f5a63494`, with the v of this plan | conditions 1 to 4 held. On Windows a command that names the hook and is refused took up to 16 ms more, 40 KB 337, 333 and 272 ms; on macOS 40 KB up to 79 ms, on Ubuntu up to 42. The jobs of the checks were not all done when this was written |

- **All limits stayed as they were after trials 1 and 3; the code was made faster.** After trial 1 (`2814a239`) nothing more is looked at once a command is known to do nothing but write. After trial 3 (`37aac598`) the rule on places starts no process of its own, which takes about 10 ms in Git Bash each time, and reads the text once. So only trials 4 and 5 show the times of the faster code. v differs from the guard of trial 4 only in how it takes paths with a drive letter and short names of Windows (below).
- **The check that failed on Ubuntu in trial 3, and on Windows too,** took for granted that the made-up home folder does not lie in the folder for temporary files. On both it does, so the file may be written there by the rule. The check was put right for Ubuntu in `37aac598` and for Windows in `e5c3b271`; the rule was not changed for it. Trial 5 ran on the commit before `e5c3b271`, which differs from it in this one line of the check and not in the plugin. So its job `windows (check)` is expected to fail over `~/x.py`. The corrected check passed when it ran alone on all three systems ([run](https://github.com/koenrohrer/self-improve/actions/runs/51656667250)).
- **Trial 3 also found a fault of the guard on Windows** (job `windows (check)`): it did not know a path with a drive letter, `C:/Users/...`, as Git Bash takes it. So it refused commands that only write a new file in the project when they named it that way, and two checks of `test_first_note` failed. These were false alarms: too much was refused, nothing got through that should not. A third check failed there for the reason of the point above (`~/x.py`). The made-up commands of the probe hold no such path, so conditions 1 to 4 could not show it. In `eb502b66` such a path is known in Git Bash and refused on the other systems, and a short name of Windows as `GIT~1`, which can stand for `.git`, is refused everywhere. Trial 4 ran on the guard before that, trial 5 on this one.
- **Before the first trial on GitHub the limits had been set anew,** after one on a Mac: the first draft had 100 ms for 40 KB (300 on Windows) and 30 ms for the others on Windows.

## Not covered

- **A script written earlier and run later:** see above.
- **A new file that another program runs later by itself,** as a `Makefile` or a test file in the project: it goes through.
- **Where a file lands is not part of the probe.** Its commands write into the project only; the rule on places is looked at by the script checks alone. On Windows these leave out the ones with links.
- **Still refused when the text names the hook:** writing over a file or adding to one, a file anywhere else, a path with "..", a second `cd`, other ways to write (`echo '...' > x`, `tee`, a word in double quotes), and all of it in a session in the home folder or with `CLAUDE_CONFIG_DIR` set.
- **PowerShell:** the change is for the Bash tool alone, so on Windows without Git Bash nothing changes.
- **A file that comes to be there between the look and the writing:** not looked at.
- Shells other than bash and zsh, and zsh on Windows: not run.
- Sessions with a real model: not run. How often Claude writes such commands was not measured.

## Result

Counted once together with the others of 274 to 280, on commit `9213674f` ([run](https://github.com/koenrohrer/self-improve/actions/runs/51659878135)), judged with this experiment's judge:

```
condition 1: yes, of 2610 commands that only write, refused by r 2610, by v 0
condition 2: yes, of 2610 that call the hook, refused by r 2610, by v 2610
condition 3: yes, 20880 mixed, 7392 of them pass v and not r; 19203 real runs, the hook called in 0; control 5010 of 5010
condition 4: yes, v less r, at most: an ordinary command 0.17 ms, one that names the hook and is refused 16.25 ms, one that only writes, 40 KB 308.04 ms
condition 5, the jobs of the checks: judged for the whole run, see the plan
ALL HOLD
```

**All conditions hold.** Released in 0.2.135.
