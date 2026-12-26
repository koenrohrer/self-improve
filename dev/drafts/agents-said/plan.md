# Experiment 355: the reply says which `AGENTS.md` a repo note keeps out (rows 102 and 109)

Once there is a `CLAUDE.local.md`, Claude Code loads no `AGENTS.md`. The line `@AGENTS.md` at the top of a new notes file helps only in the folder of that file. In a subfolder, and in a worktree inside the repo, the team's rules are gone after the first repo note. So far the reply says so only for an `AGENTS.md` above the repo.

## What changes

`variant.patch`, and `checks.patch` with the script checks, on the join `39bc2091` with the change of 354. When the first note of a repo makes a `CLAUDE.local.md`, and only then:

- **`AGENTS.md` in the main folder:** the sentence that is there already goes on: "..., loads it as before, but not in a session started in a subfolder or in a worktree inside the repo. In /config, Project instructions: claude-md-and-agents-md loads it there too."
- **`AGENTS.md` only in a subfolder, or in a worktree whose branch has no `CLAUDE.md`:** "Say so in one sentence: this repo now has a CLAUDE.local.md, and with one Claude Code no longer loads <file> in a session started there. In /config, Project instructions: claude-md-and-agents-md loads both." The first file is named, further ones are counted.
- **A note taught in a worktree inside the repo:** the plugin took a `CLAUDE.md` of the main folder for one that counts there. Claude Code passes over it, so the `AGENTS.md` of such a branch was lost in the worktree itself, and the sentence above would have been wrong. Now the notes file gets its line `@AGENTS.md`.

Where nothing is lost, nothing is said. When the user has set which files load, nothing is said either.

**It is more than two lines:** net 22 lines more in each shell (28 and 27 new, 6 and 5 gone). The first point alone is one line in each shell. The rest is the search for the files, so that the reply names a file only when it is really lost.

## Which step helps

Tried in the real Claude Code 2.1.358 on Linux, in three kinds of repo, sessions in the main folder, a subfolder, a worktree and a subfolder of that:

| Step | Where the rules come back |
|---|---|
| A `CLAUDE.md` with `@AGENTS.md` beside the `AGENTS.md` | only for a session started in that very folder; not in a subfolder, also not with one in the subfolder that points up |
| A link `CLAUDE.md` to `AGENTS.md` | everywhere, but it hides an `AGENTS.md` further down that has no such link, and has to be made for each branch |
| The setting `claude-md-and-agents-md` in `/config` | everywhere |

So the reply names the setting. Its price: it holds for all repos of the user, and one with a `CLAUDE.md` then loads its `AGENTS.md` too.

## Compared with giving the rules at the start of a session

A larger repair was built and tried under this number: the plugin gives the missing rules itself. It worked on Windows, macOS and Linux (runs 51921060742 and 51922778056), for 63 lines and up to 35 ms at every session start, and nobody knows whether a model follows rules given that way; that would take 48 real sessions. It is left out. Plan, probe and patches: commit e3b1e4d39683fb17f144f857ac98b0555bf4591a on `koen/project-thread-9hm9ru`, in `dev/drafts/agents-at-start/`.

## Seen before the plan

- Linux, `probe.py` with seeds 35592, 35593 and 35595: all conditions held in 50, 60 and 60 random repos. Earlier runs found three faults, all repaired: the worktree above, a sentence for a file that was not lost, and a file only further down in a worktree.
- One rare kind stays wrong and is a limit: an `AGENTS.md` above a repo that has a `CLAUDE.md`, lost only in a worktree without one. Nothing is said there. The probe leaves such repos out and prints how many.
- Run 51926646471, commit 19086154, seed 35594, on Windows (Git Bash, PowerShell 5.1 and 7), macOS and Linux: all conditions held; the first note took up to 248 ms longer in Git Bash, 195 and 118 in the PowerShells, 61 on macOS. `test_si.py` passed on macOS and in Git Bash, `test_windows.py` in all its parts.
- That run's two jobs without the change passed, although they should fail: the new PowerShell checks stood in a part of `test_windows.py` that has no git, and never ran. They were moved to "both". In run 51928096566 (commit b96fb0ba) "both" passes in each PowerShell (839 checks), and without the change exactly the four checks that should fail do, in each PowerShell (835 of 839), as in bash (1585 of 1589).

## The count

`run.yml` in this folder, once, on `koen/project-thread-9hm9ru`. b is the join with 354, v is b with `variant.patch`; the run first checks that v is what lies on the branch. Homes, repos and notes are made up; nothing is logged in and no model takes part.

- **app**, seeds 35501 and 35502, on Windows (Git Bash, PowerShell 5.1 and 7), macOS and Linux: `probe.py`. 40 repos drawn with the seed, with `AGENTS.md` and `CLAUDE.md` in up to seven folders, the note taught in the main folder, a subfolder or a worktree, and sessions in eight places before and after it.
- **Script checks:** every job of `.github/workflows/checks.yml` beside it, on the same commit, copied to `checks-355.yml` for that push with this branch in `push`, and with `dev/test_sync.py` as on `main` in 331f4c77.

## What follows, fixed beforehand

It passes when all of these hold for every system, shell and seed. 0 to 6 are judged by `probe.py`.

0. The test sees the fault: an `AGENTS.md` is lost in at least a quarter of the repos and none in at least a quarter, and b is silent in at least five that lose one. If not, the run counts for nothing.
1. Where a session loses an `AGENTS.md`, the reply says so and names the step.
2. Where none is lost, it says nothing of it.
3. A file that it names is one that is lost.
4. With the setting that the reply names, every rule is given again, in all eight places.
5. b and v write the same bytes, but for the line `@AGENTS.md` in a worktree beside a main folder with a `CLAUDE.md`.
6. In a repo of 20,000 files with 50 `AGENTS.md`, the first note takes at most half a second longer, by the median of 16 pairs. Later notes don't search.
7. Every job of the script checks passes, except `docs`, which may fail by the number of checks in the changelog only. A crash of Git Bash itself (row 104) is excused once: only when a failed check of `test_sync.py` prints `no answer, exit code 2147483652`. That job is run again whole, once, and then has to pass.

If one fails, nothing is released and both rows stay named limits. It is judged once. A job that GitHub ends for a reason of its own is run again with the same seed; nothing else is repeated.

When it passes and is joined, the two entries on `AGENTS.md` in `docs/limits.md` say what the reply now tells, and keep that the rules stay out until the user sets it.

## Not tested, and what stays open

- **Notes files that exist already get no such sentence.** It comes only with the first note of a repo. Who has one from an earlier version learns of it from `docs/limits.md` alone.
- A worktree made after the first note, on a branch without a `CLAUDE.md`, is not looked at when the main folder has one.
- An `AGENTS.md` that git does not track, except in the main folder and above it, and worktrees elsewhere than in `.claude/worktrees/`, are not found.
- Whether Claude passes the sentence on, and whether the user then sets it, was not tried: no model takes part.
- An interactive session, other versions of Claude Code, and a user's own Windows computer.
