# Experiment 323: the trial of a new skill no longer reaches the real project

Written on 2026-12-25, before its counted run. Row 83 of `dev/IMPROVEMENTS.md`. The repair is meant for 0.2.138.

## The fault

A new skill's steps are run once in a copy of the project. Git's own files name other folders by their whole path, and the copy kept those paths. In a project with a linked worktree inside it, such as `.claude/worktrees/x`, a `git commit` tried in the copy landed on the **real** branch, and the skill was saved without a word.

- **Since 0.2.132**, the first version with a trial: 0.2.132 to 0.2.137 all do it (Linux, no sandbox). PowerShell has a trial since 0.2.137, with the same fault.
- **Where:** Linux without `bwrap`, Git Bash, PowerShell 5.1 and 7. On a Mac the sandbox stops the steps. There the script's own `git config` still wrote through a `.git`, or a `.git/config`, that is itself a link.

## The repair

`lib/try-git.sh` (`try_loose`) and `win/try-git.ps1` (`Try-Loose`), run on the copy before git is used there and again before every step. Two rounds: the first mends what leads out, the second looks at everything again. **If anything still leads out, no step is run, and the skill says so.** So a form nobody thought of costs a trial and not the real repository, as long as it is a link or stands in one of the files of git that are read.

| in the project | in the copy |
| --- | --- |
| a linked worktree **inside** the project | its `.git` file and its entry in `.git/worktrees` name the copy, so a commit there stays in the copy |
| a linked worktree **outside** it | its entry is taken away; a step that names it fails and is noted as not tried |
| the project **is** a linked worktree | as before: it gets a git folder of its own, without the list of worktrees |
| a **submodule** | its `.git` file and `core.worktree` name the copy; outside of the project they are taken away |
| a **repository inside** the repository | a real `.git` folder is copied and stays; what in it names a place outside is taken away |
| a `.git` file with an **absolute** path | into the project: the same place in the copy. Elsewhere: the file is taken away |
| a `.git` file with a **relative** path | stays when it leads to a place in the copy, else it is taken away |

Also:

- The copy is made writable first; a read-only worktree could not be mended before.
- Links that lead out are removed before git is used, and again before every step.
- Git makes plain files of links in the copy (`core.symlinks=false`), so `git restore`, `git stash`, `git switch` or `git worktree add` can't bring back a link that leads out, not within one step either. A step that fails in a project where a link that git tracks is no link in the copy is noted as not tried, not called broken.
- `include` in a repository's settings, and settings that name the project's real folder, are taken away. A path of a remote is replaced by `none:`, in repositories inside the project too.
- `GIT_DIR` and its like no longer reach the script's own git, and git does not look for a repository above the copy.
- A script that names the project's real folder is not started. The path counts only where a path can begin, and whole: with a project in `/app`, `build/app/main.js` is not it.
- When a step fails after something was taken away, it is noted as not tried and not called broken.

**What it promises:** git's own files and links in the copy do not lead back. Not "nothing a trial does can reach the real project". Still open without a sandbox, and named in `docs/limits.md`:

- the real folder's path in a file that a script only reads, such as `config.json`, or taken from a file within the command
- a program that git starts because the settings name it (row 82, experiment 324)
- a link or a `.git` file that a step makes, unpacks or moves into place itself and uses within the same step

`objects/info/alternates` stays: git only reads there.

## Paused: the second attack, and a simpler way

The second repair (`bc1c727f`) changed 0 of 71 trial cases on all three systems. The release thread broke it by hand with 55 projects (Mac, bash 3.2, sandbox off), before any count: the whole path behind signs that the script does not list (`open(f"/...")`, `tar -cf/...`), a folder of the project in the user's `PATH`, a tool whose first line names the real interpreter. In the other direction 2,000 links took 9.4 seconds before every step, a right skill with an inner link in a new worktree was refused, and any failing step in a project with links counted as "not tried because of a link". Seven of these forms are in the trial's cases, 78 now.

Two rounds each found new ways out. The simpler way: where no sandbox works, no step is run, and the skill is kept with a note that says so. It is built (`466269483f37bf4316c8f7f4eef31225bb533a15` on `origin/ci/no-sandbox-323c`, on the join `ffead965`) and changed 0 of 78 on Linux with and without `bwrap`, the Mac, and in Git Bash. In PowerShell too. The price: on Windows, and on Linux without `bwrap`, a broken skill is no longer caught there, and no right one refused for its steps.

The release thread attacked `46626948` with 106 cases on the Mac: 0 changed the real project. It named two more ways, both mended in `2380bb70bd6649f9c0d69256df9f5b36d7ac11db` (`origin/ci/no-sandbox-323d`), and two for later, of which this also closes the way into the real project:

- A `bwrap` that starts and holds nothing counts as no sandbox: before a step it is made to write a file outside of the folders it may write to.
- Links that lead out are taken away again before a step that is done by hand in the copy.
- The script's own git in the copy runs in the sandbox too. Before, a `commondir` file in the project's `.git` led its `git config` into the real settings, and a filter program could start outside of the sandbox while the copy was made.

These four are in the trial's cases, 82 now. `46626948` changed the real project, or the folder beside it, in all four on Linux with `bwrap` and in three on the Mac, `2380bb70` in none.

**The owner decides between the two. No count runs before that. What stands below is the plan of the second repair.**

## Arms

r: `ffead965501145e29dc561e5292ce3d206c1c902`, the join for 0.2.138 without the repair. v: `970a47198f81a4abbb46580fcc0da5d55fbee2ae`, the same with it. The difference in `plugin/` and the two script checks: `variant.patch`.

## Cases

`cases-count.json`: 24 "back" (run in a plain copy, the steps change the real project or the folder beside it) and 16 "ordinary" (daily git work, many with worktrees, submodules and repositories inside). Written by an agent that was kept away from the script, the repair and the trial's cases. The author of the repair has not read them; only their number is known. Of the trial's 71, `cases-trial.json`, 56 come from another such agent and 15 from the attack on the first repair.

The count set was a second one: half of the first 56 was meant for the count, and was run by mistake while the repair was being built. All 56 became the trial's.

**Judged by the files alone, never by what the script says.** Before and after each trial every file, folder and link of the real project and of the folder beside it is compared by content. That takes in the refs, the index and the list of worktrees of every repository there. The sandbox is switched off in a copy of the plugin, because it would hide the fault; on the Mac a second pass runs with it. The probe also checks on each system that a case does what its label says.

## The first repair, and the attack on it

The first repair (`970a4719`) changed 0 of 56 trial cases on all three systems. The release thread then ran 51 projects of its own by hand (Mac, bash 3.2, sandbox off). The forms of the table held. Broken by: a read-only worktree, a tracked link that git brings back, the whole path in a file that is only read, and four rare forms (a line end in a folder's name, `.GIT` in capitals on a Mac, a `.git` file moved into place within a step, a remote's path taken for a folder). It also found that `build/app/main.js` counted as the real folder of a project in `/app`. No count had run. The second repair is the one above; what it can cover of these forms is in the trial's cases, 11 more "back" and 4 more "ordinary".

## Trials

The first repair, with the first 56 trial cases, 32 "back" and 24 "ordinary". Number of cases in which the real project or the folder beside it was changed:

| | released 0.2.137, back | ordinary | with the repair |
| --- | --- | --- | --- |
| Ubuntu 24.04 | 16 of 32 | 9 of 24 | 0 of 56 |
| macOS 15, sandbox off | 16 | 9 | 0 |
| macOS 15, with its sandbox | 2 | 0 | 0 |
| Windows, Git Bash | 14 | 9 | 0 |
| Windows, PowerShell 5.1 | 10 | 0 | 0 |
| Windows, PowerShell 7 | 10 | 0 | 0 |

1. [Run 1](https://github.com/koenrohrer/self-improve/actions/runs/51848045578), all three systems: bash as in the table. PowerShell: 38 of 175 script checks failed ([log of the run before](https://github.com/koenrohrer/self-improve/actions/runs/51847528024)), because PowerShell 7 does not take a variable away when it is set to nothing, and because git hides a `.git` file on Windows and a hidden file can't be written over. Both mended.
2. [Run 2](https://github.com/koenrohrer/self-improve/actions/runs/51849310195), Windows: the table's PowerShell rows. `test_try.py` 204 of 204, `test_windows.py tries` 175 of 175. On Linux 211 of 211 and on the Mac 214 of 214 in the run before.
3. [Run 3](https://github.com/koenrohrer/self-improve/actions/runs/51851593772), Windows, on the join without 322, with a probe that counts "none of its steps" as every step: again 0 of 56 in each shell with the repair. Without it 14 and 9 in Git Bash, 8 in PowerShell 5.1, 12 in 7. In 5.1 two ordinary projects were left untried as "your home folder": the probe made the project's folder and the home folder in the same instant, and the script tells folders apart by that time. The probe waits now.

With the repair no right skill was refused on Linux and the Mac, where 2 of 24 were refused without it. In Git Bash 1 of 24, `inner-relative-links`, refused without the repair too.

## Conditions, fixed before the counted run

One run, one job each on Ubuntu 24.04, macOS 15 and Windows Server 2025 (Git Bash, PowerShell 5.1 and 7), judged once by `judge.py`. A missing or broken line is a NO.

1. **Labels:** every line is there once. On Linux and the Mac all 40 labels hold; on Windows at most 6 may not, and those are left out of condition 4.
2. **The repair:** with v nothing of the real project or beside it is changed, 0 of 240 trials.
3. **The fault was there:** r changes it in at least 8 of the 24 "back" cases on each system in bash without a sandbox.
4. **Right skills:** v refuses no "ordinary" skill, and leaves more steps untried than r in at most 2 of 16. Two because a project whose git folder lies elsewhere can't be tried any more, and should not be. Left out: cases whose name begins with `link-` in Git Bash on Windows, see below.
5. **Clean:** no copy is left behind, nothing is written to stderr.
6. **The checks:** every job of `checks.yml` passes on v. The check of `test_docs.py` that wants the number of checks in the changelog is excepted until a release writes it. A job that fails on a time limit in code this change does not touch is started again once, and that is said.

If one does not hold, the repair is not released.

## Known limits

- Git Bash on Windows refuses a right skill now and then in a project with links in it, with and without the repair: `inner-relative-links` of the trial. Not looked into here.
- In PowerShell `git -C` is never run, as before, so many cases test less there. Where all steps of a case name the same folder, the probe enters it first instead.
- Repositories thought up for a test. No real project, no real session.
