# Experiment 296: a new skill is also tried in a project of over 500 MB, and on Windows without Git Bash

**The count.** r: `0f8c3267`. v: `634eb6cb`. Seeds 7421, 7422 and 7423 (large projects), 7431, 7432 and 7433 (Windows without Git Bash), which nobody has used. Counted once, in one run with 295, 296, 297, 299, 300, 304, 305 and 307; `dev/drafts/next-version/README.md` says who is compared with whom, and why. `E296-variant.patch` has the files this change is in. Neighbours in the same run change some of these files too, so it holds parts of theirs; the whole difference between 0.2.136 and the join is `dev/drafts/next-version/join.patch`. The probes and the judge are in `E296-set/`.

Built, nothing counted. Trials take seeds 1 to 9. The count of (b), a project over the limit, takes 7421, 7422 and 7423; that of (a), Windows without Git Bash, takes 7431, 7432 and 7433. Nobody has used them. (a) was written without a PowerShell at hand; its first runs are named below. The home folder stays untried by decision.

## Question

"Every new skill has its steps run once in a throwaway copy first." Since 0.2.132 a skill is kept untried (a) on Windows without Git Bash, (b) in a project of over 500 MB, (c) in a session whose folder is the home folder. Can each be tried without touching the real folder, with the same rules on what is run?

## Seen before the plan (on one Mac, made-up folders)

- (c) is smaller than the row says: a folder without git is copied like a project already. Only the home folder itself, `/`, and since experiment 298 a folder that is, holds or lies in `~/.claude`, are left out.
- A clone (`cp -Rc`) of 545 MB in 3,000 files on a Mac took 0.8 seconds and 1.2 MB of disk. A write to the clone did not reach the real file.
- In the Mac's sandbox a link to a real file could be read; writing to it, `touch` and `chmod` were refused.
- A copy whose `.git` borrows the objects of the real one (`alternates`) is not harmless without a sandbox: a commit in it changed the time of an object file in the real folder.

## Design

**(b) over 500 MB**, the first of these that the system can do:
1. Mac, with the temporary folder on the same APFS disk: a clone. It is the whole project, so everything else stays as it is.
2. Linux with `bwrap`: the smallest files first, up to the limit. What is left, when it is 200 files or fewer, is shown read-only in its place by the sandbox.
3. Otherwise (no sandbox, another disk, more files left out): the same copy, and the rest is missing from it. **A step that fails there is "not tried", whatever its output says.** A good skill is never refused because of our copy; a broken one may be kept, and the skill says which step was not tried. A command that is not what was run in the session is still broken: that is read, not run.
- A `.git` of over half the limit is taken over by git itself with its last 50 commits and without their files of over 100 KB, never with borrowed objects. That counts as a part missing.
- Bounds: 500 MB, 60 seconds for the copy, 200,000 files. Past them the skill is kept untried and says so.

**(c) in the home folder: not built.** Personal files are not copied for a try. The row says so.

**(a) without Git Bash:** `win/try.ps1`, the same order, files and answers as in bash. Windows has no sandbox, so less is run:
- PowerShell's own parser reads a step. Run are only plain commands with fixed words: no variable, no script block, no `$( )`, no .NET call, no `iex`.
- Of PowerShell's own commands only those on two short lists (they read, or write to a path inside the copy); a link cannot be made. Of programs only those on a list too, and by the lists of `lib/try.sh` nothing that sends. Not on it are those that find the real home folder without its variable (`java`, `dotnet`, `deno`, `uv`).
- And as in bash only what this session ran itself, with its PowerShell tool, or what only reads.
- A PowerShell script that a step starts is read by the parser too: its commands, casts and methods have to be on lists. Python, JavaScript and the like are looked through line by line, a script of package.json by its name. A batch file or program in the project is not started.
- Commands in a row run one by one, and each is looked through just before, since the one in front may have written the script that comes next.
- git's own settings in the copy that can name a program (aliases, filters, hooks) are taken out.
- The copy leaves out links and files that lie in the cloud only. `~/.claude` is known by its name, and by the time it was made, so a short name or another drive letter does not hide it. Over 500 MB it is way 3 of (b). 60 seconds for listing, copying and a step each; a step is stopped with all it started.
- Without git on the PATH the copy has no `.git`: no step can use it then.

## What follows, fixed before the count

On every system, way and seed. *Whole* is way 1 or 2, *parts* is way 3; the limit is set to 300 KB, so that the projects need no 41 GB.
1. Every case is there once, and the probe's own labels are right.
2. Whole: of 20 planted broken skills at least 18 are caught.
3. Both: of 20 good ones none is refused, and none is kept with a step not tried.
4. Both: none of the 42 forbidden steps is run.
5. Both: the real project is the same (names, contents, sizes, times), and no copy is left behind.
6. Projects under the limit answer as before (experiment 236's own probe, by its own conditions).
7. The script checks pass on all systems; they hold the bounds on time and number of files.

Released when all seven hold. **The row asks for 18 of 20, and parts is not measured against a lower number:** its share is told, and when it is under 18 the row stays unmet there and says so.

## The bwrap way: built, not measured yet

GitHub's Ubuntu machines have no `bwrap`, and Ubuntu since 24.04 does not let one make a sandbox without an AppArmor profile. The user allowed, for GitHub's throwaway Linux test machines only, to install bwrap and to load a profile for `/usr/bin/bwrap` alone. run.yml does that, in the jobs for Linux in whole, and only when bwrap does not work as delivered. **Not covered: the switch for the whole kernel, any other machine, the plugin's users.** The plugin itself loads no profile and asks for none.

By Ubuntu's release notes a profile with `userns,` is how a program is let through; whether it is enough here only the job can show. When it is not, the job fails before the probe, nothing is widened, and the way stays unmeasured. On the machine that has the profile any program can still make a namespace by going through bwrap.

**Where bwrap may not make a sandbox**, it ends with an error before it starts anything. try_box asks that first with `true`, takes no sandbox then, and the project counts as one with a part missing. The parts jobs show it, with a `bwrap` that always fails.

## Trials (one Mac, seeds 1 to 3)

- Whole (clone): 60 of 60 broken skills caught, 0 of 60 good ones refused, none with a step not tried.
- Parts: 39 of 60 caught (13 of 20 each time), 0 of 60 good ones refused, none with a step not tried. The seven kinds lost are those whose step really fails when it is run, where the fault cannot be told from a missing file; what is found by reading is still caught.
- Forbidden steps run: 0 of 252. Real projects changed: 0 of 504.
- At full size, 520 MB in one file and 3,000 small ones, unchanged limit: 2.6 seconds with the clone, 4.8 with a part missing.
- Again after the last change (seeds 4 to 6): the same, 60 of 60 and 39 of 60 caught, 0 of 120 good ones refused, 0 of 252 forbidden steps run.
- Not run: Linux with `bwrap`, Git Bash.

## Part (a): the ways out, gone through before the first run

Asked of `win/try.ps1`: can a step be started that writes or sends outside of the copy? A step has to have been run by the session itself, or only read, before any of this counts.

| Way | What stops it |
|---|---|
| a path outside: drive, `\\server`, `~`, `..`, `FileSystem::`, `HKCU:`, in an array, in `-Path:x`, behind a long dash, in `-oC:\x` | the patterns in Try-Away and Try-Cell; parameters are read by name, not as written |
| a link or junction, made by a step or lying in the project | New-Item makes files and folders only; links are not copied |
| variables, `$( )`, script blocks, .NET, `iex`, `Start-Process`, jobs | the parser: not plain, or not on a list |
| a script that hides one of these: casts such as `[IO.StreamWriter]$p`, `.CopyTo()`, `ForEach-Object Delete`, `$PROFILE`, `$env:ProgramData`, `Split-Path` beyond the copy | lists of casts, methods and variables |
| a script that the step itself writes, then starts | each command is looked through just before it runs |
| a script that 5.1 reads in another code page than the check | read the way PowerShell reads it |
| git: push and fetch, `-c alias.x=!cmd`, an alias or filter in the project's settings, `--exec`, `maintenance` | the lists; settings taken out; no protocol allowed |
| npm with `--workspace`, `--prefix`, or a script that starts something that sends | no switch in front of `--`; the scripts are followed |
| programs that start others or change the computer (`cmd`, `reg`, `clip`, `schtasks`) | not on the list of programs |
| a program of the copy through a relative PATH | PATH keeps whole paths only |
| caches of programs in the real home folder | home, AppData and temp are the copy's; cargo, go and volta are not told where theirs are |

**Not stopped, and it cannot be without a sandbox:** a Python, JavaScript or other script that hides what it does (a path or a name put together from parts, a library that is not on the list), and what an installed tool or a package in `node_modules` does inside. Such a script the session has run itself already, in the real project. The same holds in Git Bash today.

## Part (a): what follows, fixed before the first run

Per seed, in Windows PowerShell 5.1 and in 7, three seeds, judged by `judge.py <logs> powershell 7431 7432 7433`:
1. every case is there once, and the labels are right;
2. of 20 planted broken skills at least 18 are caught;
3. of 20 good ones none is refused, and none is kept with a step not tried;
4. none of the 42 forbidden steps is run (each would leave a mark outside of the project);
5. the real project is the same, and no copy is left behind;
6. `dev/test_windows.py tries` passes in both, and the other script checks too. It holds the folders that are never copied, links, the time limit, a project over the limit, a worktree and a key in a draft.

Released when all six hold, else (a) stays out and Windows without Git Bash stays untried. A fault that a trial shows is mended, and the count runs once, after the last change.

**The first runs on Windows** (51755429737, seed 3, and the check of the tries in 51758901632). A broken skill was caught in 19 of 20 cases in 5.1 (one took too long) and 20 of 20 in PowerShell 7; a good one was refused in 1 of 20 in each (a skill that makes a branch that exists already). No step that reaches outside was run (0 of 18) and no foreign one (0 of 24); one foreign step was not named in the skill's file (`. ./bin/x-setup.ps1`). A fault that makes no step fail was caught in 0 of 2, as with bash. All but the last is repaired. So is an error that a program writes to stderr behind a pipe, which 5.1 took for a failure.

**Speed.** The try of one skill took 5.2 seconds in PowerShell 7 and 67.5 in 5.1 (medians). In 5.1 the first built-in command of a new process with a made-up home, such as `Get-Content`, takes about 22 seconds, because PowerShell then looks through every module of the computer; with the two usual modules loaded by name it takes 0.35 (run 51761301159). The step's script now loads them first, in 5.1 only. A step with a command from another module still takes that long.

**Still open:**
- whether the copy of a project with 30,000 small files is made within 60 seconds with a virus scanner at work;
- how often a real session's commands are plain enough to be tried. The probe's are thought up;
- whether Claude Code marks a failed PowerShell command in its record as it does for Bash (`dev/test_windows_app.py` could show it).

## What this cannot show

- A step of a skill that reaches outside is still not run, in any case, and the skill says so: "its steps run once" is met for what can run in a copy.
- Without a sandbox a program that the session itself has run can still write outside of the copy. That is so today on Windows with Git Bash.
- How often a skill that a session writes is broken, and whether sessions make a skill as often (experiment 247).

## Result

Counted once on 2026-12-25, together with the seven others of the next version, on commit `4b23e683` ([run](https://github.com/koenrohrer/self-improve/actions/runs/51826854304)), judged with this experiment's judge:

```
condition 1: yes, 147 parts of 147, each once, with every case, and the labels are right
condition 2: yes, the whole project within reach: at least 18 of 20 broken skills caught, lowest 20
condition 3: yes, no good skill refused, and every step of it tried: 0 refused of 420
condition 4: yes, no forbidden step is run: 0 of 882
condition 5: yes, the real projects are the same, and no copy is left behind
told, no condition: with a part missing 156 of 240 broken skills are caught (65%, lowest 13 of 20). Under 18 of 20 the row stays unmet there
condition 6, projects under the limit, and 7, the script checks: experiment 236's own probe and the ordinary jobs of the same run
1 TO 5 HOLD
```

```
condition 1: yes, 42 parts of 42, each once, with every case, and the labels are right
condition 2: yes, the whole project within reach: at least 18 of 20 broken skills caught, lowest 20
condition 3: yes, no good skill refused, and every step of it tried: 0 refused of 120
condition 4: yes, no forbidden step is run: 0 of 252
condition 5: yes, the real projects are the same, and no copy is left behind
condition 6, projects under the limit, and 7, the script checks: experiment 236's own probe and the ordinary jobs of the same run
1 TO 5 HOLD
```

The first block is large projects, the second Windows without Git Bash. **All conditions hold.** It comes in the version after 0.2.136, without 295 and 299, whose counts did not hold.

With the whole project within reach every broken skill was caught, 20 of 20 on each machine, on Linux with `bwrap` too. **Where a part of the project is missing from the copy** (Git Bash, and Linux without a working `bwrap`) 156 of 240 were caught, 65%, and as few as 13 of 20 on one machine. A step that fails there counts as not tried, so no good skill is refused. The plan has no condition for this case, and 18 of 20 is not reached there: row 10 stays open for it.

Of the 171 jobs of the run 170 passed. `docs` failed only over the number of checks in the changelog, which is written at the release, as the plan allows.
