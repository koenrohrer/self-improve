# Experiment 355: The reply says which `AGENTS.md` a repo note keeps out

**Released in 0.2.139.** The plan was on `main` before the count, first written in `ee7afcde`, then in `dev/drafts/agents-said/plan.md`. Its scripts and patches now lie in `E355-set/`, as they were; where they name a path, it is the old one.

Once there is a `CLAUDE.local.md`, Claude Code loads no `AGENTS.md`. The line `@AGENTS.md` at the top of a new notes file helps only in the folder of that file. In a subfolder, and in a worktree inside the repo, the team's rules are gone after the first repo note. So far the reply says so only for an `AGENTS.md` above the repo.

## What changes

`variant.patch`, `checks.patch` with the script checks and `limits.patch` for `docs/limits.md`, on the join after 0.2.138 at `62099860f93d97e11be4abb4d9d2ed3e4e5e816c`, which holds 344, 345, 354 and the repair for a moved settings folder. When the first note of a repo makes a `CLAUDE.local.md`, and only then:

- **`AGENTS.md` in the main folder:** the sentence that is there already goes on: "..., loads it as before, but not in a session started in a subfolder or in a worktree inside the repo. In /config, Project instructions (instructionFiles): claude-md-and-agents-md loads it there too; that setting holds for all of the user's repos."
- **`AGENTS.md` only in a subfolder, or in a worktree in `.claude/worktrees/` or `.worktrees/` whose branch has no `CLAUDE.md`:** "Say so in one sentence: this repo now has a CLAUDE.local.md, and with one Claude Code no longer loads <file> in a session started there. In /config, Project instructions (instructionFiles): claude-md-and-agents-md loads both; that setting holds for all of the user's repos." The first file is named, further ones are counted.
- **`AGENTS.md` above the repo:** the sentence that is there names the key and says that the setting holds for all repos, too.
- **A note taught in a worktree inside the repo:** the plugin took a `CLAUDE.md` of the main folder for one that counts there. Claude Code passes over it, so the `AGENTS.md` of such a branch was lost in the worktree itself, and the sentence above would have been wrong. Now the notes file gets its line `@AGENTS.md`.

Which `CLAUDE.md` counts is asked in one place now (`ends_agents`, `Test-EndsAgents`), with the join's narrower rule for that of `~/.claude`, for the old search and the new one.

Where nothing is lost, nothing is said. When the user has set which files load, nothing is said either.

**It is more than two lines:** net 27 lines more in each shell (36 and 34 new, 9 and 7 gone). The first point alone is one line in each shell. The rest is the search for the files, so that the reply names a file only when it is really lost.

## Which step helps

Tried in the real Claude Code 2.1.358 on Linux, in three kinds of repo, sessions in the main folder, a subfolder, a worktree and a subfolder of that:

| Step | Where the rules come back |
|---|---|
| A `CLAUDE.md` with `@AGENTS.md` beside the `AGENTS.md` | only for a session started in that very folder; not in a subfolder, also not with one in the subfolder that points up |
| A link `CLAUDE.md` to `AGENTS.md` | everywhere, but it hides an `AGENTS.md` further down that has no such link, and has to be made for each branch |
| The setting `claude-md-and-agents-md` in `/config` | everywhere |

So the reply names the setting, by its key as well (`instructionFiles`), because nobody has looked at the label on the `/config` screen. Its price: it holds for all repos of the user, which the reply says, and one with a `CLAUDE.md` then loads its `AGENTS.md` too.

## Compared with giving the rules at the start of a session

A larger repair was built and tried under this number: the plugin gives the missing rules itself. It worked on Windows, macOS and Linux (runs 51921060742 and 51922778056), for 63 lines and up to 35 ms at every session start, and nobody knows whether a model follows rules given that way; that would take 48 real sessions. It is left out. Plan, probe and patches: commit e3b1e4d39683fb17f144f857ac98b0555bf4591a on `koen/project-thread-9hm9ru`, in `dev/drafts/agents-at-start/`.

## Seen before the plan

- **The first form of this change,** on an older base: run 51926646471 (seed 35594, Windows with Git Bash, PowerShell 5.1 and 7, macOS and Linux) held all conditions. Its new PowerShell checks stood in a part of `test_windows.py` without git and never ran; they were moved to "both". The release thread tried it with random repos and four worktrees on Linux, macOS and Windows (Git Bash): it took no rule from anywhere, and gave some back in 10 and 13 of 70 repos.
- **This form,** on Linux: `probe.py` with seeds 35582 and 35583 held all conditions, and the release thread's script with seed 71 found in 36 repos no rule taken, none added, no loss without a word and no false word (that before `.worktrees/` was added).
- With one seed the first form of the probe drew too few repos where nothing is lost and failed condition 0. It now draws more repos with few files, and a worktree in `.worktrees/`.
- Run 51933359421, commit 52df3ea2, seed 35585, on Windows (Git Bash, PowerShell 5.1 and 7), macOS and Linux: all conditions of `probe.py` held, with `.worktrees/`; the first note took 266 ms longer in Git Bash, 166 and 131 in the PowerShells, 49 on macOS. `test_si.py` passed on macOS and in Git Bash, "both" and "alone" in each PowerShell. Without the change exactly the five checks that should fail do, in each PowerShell (835 of 840). The base has moved since, in documents and `dev/test_config_dir.py`; the plugin is the same.
- "moved" held all rules in that run with the variable set. With it unset only its rule 7 failed, in all three shells: it compares the replies as well. With the replies taken out, as in the count, it passed on Linux; in PowerShell that form was not run.
- One rare kind stays silent and is a limit: an `AGENTS.md` above a repo that has a `CLAUDE.md`, lost only in a worktree without one. The probe leaves such repos out and prints how many.

## The count

`run.yml` in this folder, once, on `koen/project-thread-9hm9ru`. b is the join, v is b with `variant.patch`; the run first checks that v is what lies on the branch. Homes, repos and notes are made up; nothing is logged in and no model takes part.

- **app**, seeds 35501 and 35502, on Windows (Git Bash, PowerShell 5.1 and 7), macOS and Linux: `probe.py`. 40 repos drawn with the seed, with `AGENTS.md` and `CLAUDE.md` in up to eight folders, the note taught in the main folder, a subfolder or a worktree, and sessions in nine places before and after it.
- **moved**, seed 35503, on Linux and in both PowerShells, with `CLAUDE_CONFIG_DIR` set and without: `dev/drafts/join-139/probe.py` of the join, because this change rewrites the code its rules are about. Its rule 7 says that nothing changes when the variable is unset; the replies are taken out of that comparison (`run.yml`), because this change alters them on purpose.
- **Script checks:** every job of `.github/workflows/checks.yml` beside it, on the same commit, copied to `checks-355.yml` for that push with this branch in `push`, and with `dev/test_sync.py` as in the join.

## What follows, fixed beforehand

It passes when all of these hold for every system, shell and seed. 0 to 6 are judged by `probe.py`, 7 by the join's probe.

0. The test sees the fault: an `AGENTS.md` is lost in at least a quarter of the repos and none in at least a quarter, and b is silent in at least five that lose one. If not, the run counts for nothing.
1. Where a session loses an `AGENTS.md`, the reply says so, names the step, and says that the setting holds for all of the user's repos.
2. Where none is lost, it says nothing of it.
3. A file that it names is one that is lost.
4. With the setting that the reply names, every rule is given again, in all nine places.
5. b and v write the same bytes, but for the line `@AGENTS.md` in a worktree beside a main folder with a `CLAUDE.md`.
6. In a repo of 20,000 files with 50 `AGENTS.md`, the first note takes at most half a second longer, by the median of 16 pairs. Later notes don't search.
7. The join's rules for the first repo note hold in all six jobs of "moved".
8. Every job of the script checks passes, except `docs`, which may fail by the number of checks in the changelog only. A crash of Git Bash itself (row 104) is excused once: only when a failed check of `test_sync.py` prints `no answer, exit code 2147483652`. That job is run again whole, once, and then has to pass.

If one fails, nothing is released and both rows stay named limits. It is judged once. A job that GitHub ends for a reason of its own is run again with the same seed; nothing else is repeated.

When it passes, `limits.patch` goes with it.

## Result, 2026-12-26: passed

Runs 51938935692 (the count, 12 of 12 jobs) and 51938935646 (the script checks, 65 of 66), both on d09c6276. Judged once; no job was run again, and no crash of Git Bash had to be excused. Every condition line is in `count.txt`.

- **Conditions 0 to 5** held in Git Bash, PowerShell 5.1 and 7, on macOS and Linux, with both seeds. The first note takes an `AGENTS.md` from some session in 22 of 40 repos with each seed; without the change the reply was silent in 12 and 16 of them, with it in none. It never spoke of a loss where there was none.
- **Condition 6,** at most 500 ms longer in a repo of 20,000 files: 17 and 17 ms on Linux, 52 and 63 on macOS, 142 and 250 in PowerShell 5.1, 115 and 203 in 7, **223 and 456 in Git Bash**. The last is close to the limit; it is paid once per repo.
- **Condition 7:** the join's rules for the first note held in all six jobs.
- **Condition 8:** every job passed but `docs`, which failed on the one number the plan allows: the changelog says 1552 script checks, 1595 ran and passed. Whoever joins the change writes the new number.

**What the random repos did not touch:** the added line `@AGENTS.md` for a note taught in a worktree beside a main folder with a `CLAUDE.md`. No repo of the two seeds was of that kind. It rests on the script checks in every shell and on one repo of the trial (seed 35585).

The change can go into the next version: `variant.patch`, `checks.patch` and `limits.patch`.

## Not tested, and what stays open

- The setting in a repo's own settings files does nothing in Claude Code, so the plugin does not look there.
- The label "Project instructions" on the `/config` screen: nobody has looked at it.
- **Notes files that exist already get no such sentence.** It comes only with the first note of a repo. Who has one from an earlier version learns of it from `docs/limits.md` alone.
- **A `CLAUDE.local.md` that is there already with only a comment or front matter in it:** the first note added to it ends the loading of `AGENTS.md`, in the main folder too, and the reply says nothing of it, because no new file is made. It is so in 0.2.138, stands in `docs/limits.md`, and this change neither repairs nor tells it.
- A worktree made after the first note, on a branch without a `CLAUDE.md`, is not looked at when the main folder has one.
- An `AGENTS.md` that git does not track, except in the main folder and above it, and worktrees inside the repo elsewhere than in `.claude/worktrees/` and `.worktrees/`, are not found.
- Whether Claude passes the sentence on, and whether the user then sets it, was not tried: no model takes part.
- An interactive session, other versions of Claude Code, and a user's own Windows computer.
