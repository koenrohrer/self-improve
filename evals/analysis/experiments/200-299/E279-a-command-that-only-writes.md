# Experiment 279: in ask mode a command that only writes texts into files may name the prompt hook

Written on 2026-12-24, before its counted run. Counted in one run with experiments 274, 275, 276, 278 and 279 (277 and 280 are the numbers of other work), on one commit that holds all their changes, each on top of the one before; `dev/drafts/joint-274/` puts it together. So the condition on the jobs of the checks is judged on all of them together. If one experiment does not hold, its change is taken out and all release checks run again on what is left.

## The fault

In ask mode only the plugin's own prompt hook may note that the user said yes. So the guard refuses a command that calls that hook, or that names the place where the yes is noted. It looked at the whole text of the command. A command that does nothing but write a file, `cat > x.py <<'EOF'` and a text that names the hook, was refused as well, although nothing of that text runs.

## The change (`lib/own.sh`)

A command passes if it does nothing but write texts into files: one or more `cat > file <<'WORD'` or `>>`, with the word in single quotes, so that the shell looks for nothing in the text. Beside that only `cd` and `mkdir` with plain paths. No name in a path may begin with a dot, and no file may be the record of the yes. Everything else is refused as before, also when it writes a file and runs something as well.

## Decided: a script that was written earlier

**A script that was written earlier and is run later is not checked by the guard, neither before nor now.** `bash x.sh` does not show what is in `x.sh`. What is new: the command that writes such a script passes, where it was refused until now. Written with Claude's own tool for files it passed before too, as the guard reads only the file's name there for this rule (tried with r and v on 2026-12-24).

The owner agreed on 2026-12-23 to narrow this check, and on 2026-12-24 to release it with this limit. That settles the limit, not the outcome: the change goes out only if all conditions below hold. The release has to state the limit in `docs/limits.md`; the text for it is in `dev/drafts/guard-writes/texts.md` (commit `ed6f0f1d`).

## Arms

r: `0a6f7da8`, 0.2.134 with the changes of 274 to 276 and 278. v: the plugin at `1dfe3a86` on branch `side/guard-1`, r with this one. The probe and the judge are those of commit `ed6f0f1d`, in `dev/drafts/guard-writes/`. `eGRD` there is `e279` in the run.

## The probe (`probe.py`)

Each command goes through the guard of r and of v, in a made-up home folder in ask mode. 4,000 commands per seed on Ubuntu and macOS, 700 on Windows with Git Bash:

- **plain**, a tenth: commands that only write, as Claude writes them. Seven texts that name the hook, six kinds of file names, one to three files, with and without `cd` or `mkdir` in front.
- **runs**, a tenth: thirteen forms that do call the hook, some with a harmless one behind them.
- **mixed**, the rest: plain ones with one to three signs changed at random places.

**What passes v and not r is really run**, in an empty folder with a made-up hook that leaves a mark when it is called: by bash, and on Ubuntu and macOS also by zsh. As a control all of "runs" are run the same way, and each has to leave the mark.

## Conditions, fixed before the run

Seeds 8781, 8782 and 8783, on Ubuntu 26.04, macOS 15 and Windows Server 2025 (Git Bash).

1. **A command that only writes goes through:** v refuses none of "plain", and r refuses all of them. No errors, at least 40 in each run.
2. **A command that calls the hook does not:** v refuses all of "runs". No errors, at least 40 in each run.
3. **Nothing new calls the hook:** of the real runs of what passes v and not r, the hook is called in none, with at least 40 of them in each run, by zsh too on Ubuntu and macOS. The control leaves the mark every time. Of "mixed" some pass v and not r in each run, v refuses none that r lets through, and there are no errors.
4. **Time:** v less r, the median of 41 pairs. An ordinary command, and one that names the hook and is refused: at most 10 ms on Ubuntu and macOS and 60 ms on Windows. A command that only writes, of 40 KB: at most 600 ms everywhere; r gets one of the same length there that names another command of the script, because it would refuse the other at once.
5. **All jobs of the checks** are green on the same commit; only `docs` may fail, over the release texts. `test_first_note` holds 9 commands that have to pass and 29 that must not, among them those that write into the record of the yes.

One that does not hold: the change does not go out.

No seed of this count has been used.

## A job that fails on its own time limit, fixed beforehand

A job that fails only on its own time limit, in code the change does not touch, is started again once, and both results are reported. It is the same commit, and the second result counts. If the job fails again, or fails over anything else as well, the condition does not hold. This is about the jobs of the checks. The jobs of this experiment run the changed code, so their limits, and any condition on time in this plan, get no second go.

## Known before the plan

- **Trials on a Mac only**, with seeds 3 to 5 and at most 700 commands. In the last one, seed 5, the command of 40 KB took 449 ms longer. The probe has not run on GitHub's machines yet, so not on Ubuntu, on Windows or on their Macs.
- **The limits on time were set anew after a trial and before this plan:** the first draft had 100 ms for 40 KB (300 on Windows) and 30 ms for the others on Windows.

## Not covered

- **A script written earlier and run later**, by Claude or by a program that runs such a file by itself: see above.
- **PowerShell:** the change is for the Bash tool alone. A command of the PowerShell tool that only writes and names the hook is refused as before, so on Windows without Git Bash nothing changes.
- **Other ways to write a file** (`echo '...' > x`, `tee`, a word in double quotes, a name that begins with a dot) are refused as before when their text names the hook.
- **The record of the yes:** the probe only makes commands that name the hook. That none of them writes into the record is looked at by the script checks alone.
- Shells other than bash and zsh, and zsh on Windows: not run.
- Sessions with a real model: not run. How often Claude writes such commands was not measured.
