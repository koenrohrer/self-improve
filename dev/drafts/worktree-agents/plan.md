# Experiment 332: a repo note from a worktree, where an `AGENTS.md` is loaded by itself (row 88)

Experiment 328 puts a repo note taught in a worktree into the main folder's `CLAUDE.local.md`, so that it outlives the worktree. The real Claude Code then showed a harm that 328 could not see: in a repo with an `AGENTS.md` and no
`CLAUDE.md`, the team's rules are no longer loaded in that worktree after such a save. Claude Code loads `AGENTS.md` by itself only while there is no `CLAUDE.md` or `CLAUDE.local.md`; the new file loads it again with the line
`@AGENTS.md`, but seen from the worktree that line leads out of the session's folder, and Claude Code skips it.

## What changes

`variant.patch`, against `ffead965` (the joined 0.2.138) with the counted patch of 328 (`dev/drafts/lost-notes/variant.patch`). Where the worktree or the main folder has an `AGENTS.md` that is loaded by itself, the note stays in the
worktree, as in 0.2.137. Everywhere else it goes to the main folder, as in 328. The condition is in `lib/switches.sh` (`mode_repo_notes`) and in `win/si.ps1` (`Get-RepoFile`). Nothing else changes.
The price: in a repo with only an `AGENTS.md`, a note taught in a worktree still goes with the worktree.

## Seen before the plan

- On Linux here, and in runs 51877458806 (seed 21, macOS and Ubuntu) and 51877569371 (seed 22, Windows: Git Bash, PowerShell 5.1 and 7): all eight conditions held in every shell.
- 328's own probe on b against v, seed 33299 on Windows (run 51877569371): every condition held in all three shells and in sync.
- The script checks named below, run 51877458810 on commit `ba158f4`: 18 of 18 jobs passed.
- In the first of these runs both Windows jobs stopped before the test, because Windows had written other line ends into some of the files. `run.yml` now sets the line ends.
- The probe at first wrote Claude Code's setting for loading both files in the wrong place in `settings.json`. That was put right before these runs.

## The count

`run.yml` in this folder, on `koen/project-thread-9hm9ru`, on Windows, macOS and Linux. b is `ffead965`, r is b with 328, v is r with this change. The run first checks that v is exactly that. Homes, repos, notes and keys are made up.

- **app**, seeds 33201 and 33202: `probe.py` with Claude Code 2.1.358 and a stand-in for the model's server; nothing is logged in and no model takes part. Ten kinds of repo, in each of b, r and v and each shell. It looks at what the
  program sends: which rules and notes are in it before and after a save from the worktree, in the worktree, in the main folder and in a new worktree.
- **rest**, seeds 33211 to 33213: the probe of 328, unchanged, b against v.

## What follows, fixed beforehand

It passes when all of these hold for every system, shell and seed. The probes judge them themselves.

1. Every `AGENTS.md` of the repo that was loaded before the save is loaded after it: in the worktree, the main folder and a new worktree.
2. No rule of any kind is missing in v that is loaded in b.
3. r loses the rules in the kinds "AGENTS.md", ".claude/AGENTS.md" and "both AGENTS.md". If not, the probe did not test the fault, and the run counts for nothing.
4. The note is saved and loaded in the worktree, in every kind.
5. Where no `AGENTS.md` is loaded by itself, the note is in the main folder and loaded in a new worktree after the first is removed. In b it is not.
6. Where one is, the note stays in the worktree, as in 0.2.137.
7. Ask mode and the secret guard refuse every one of 44 changes to the notes file, in the worktree and in the main folder: `rm`, `sed -i`, `mv` and `>` by full and relative path, and a write, an edit and a shell command with a made-up key.
8. Reading the file, and commands on other files, are not refused.
9. All conditions of 328's own probe hold, with the limits in `dev/drafts/lost-notes/plan.md`.

Beside it, on the same commit: `test_si`, `test_sync` and `test_team` on macOS and in Git Bash, and `test_windows.py` "both", "alone" and "locks" in both PowerShells. Each has to pass.

If any condition but the third fails, 0.2.138 takes 328 without its worktree part (`d69d4447` on `koen/project-thread-gzlx75`), and row 88 stays open. A job that GitHub ends for a reason of its own is run again with the same seed;
nothing else is repeated.

## Not tested

An interactive session: Claude Code may ask there whether files outside the folder may be loaded. Whether Claude Code removes a clean worktree at exit, which is read in its documentation. Other versions of Claude Code than 2.1.358,
and a user's own Windows computer.
