# Experiment 353: the first repo note, taught in a worktree (what is left of row 88)

With the change of 344 a repo note from a worktree inside the repo outlives it only where the main folder already has notes. The first note of a repo still goes with the worktree, and the reply says so. This closes that for a repo with a `CLAUDE.md`.

## What changes

`variant.patch`, and `checks.patch` with its script checks, on top of the two patches of 344 in `../worktree-agents/`, about ten lines in bash and PowerShell.

- **One more condition: the note also goes to the main folder when a `CLAUDE.md` with text lies both there and in the worktree.** With one, Claude Code did not load the repo's `AGENTS.md` before either, so a new `CLAUDE.local.md` takes no
  rules away. In both, because a `CLAUDE.md` in the main folder alone (not in git, or only on its branch) does not count in a worktree: the first draft asked for the main folder's only, and other worktrees lost their `AGENTS.md`.
- **A `CLAUDE.md` with only front matter counts as one without text,** as for Claude Code. Up to now the first repo note beside one ended the loading of `AGENTS.md`, in the main folder too. That closes one of the two rare forms that 332 left open.

Everything else is as in 344. In a repo without a `CLAUDE.md` the first note still stays in the worktree, and the reply says so.

## Seen before the plan

- In the real Claude Code 2.1.358 on Linux, 24 forms of a `CLAUDE.md` beside an `AGENTS.md`: which ones count. Front matter is what stands from a first line `---` to the next line `---`, blanks aside, also when it is no YAML; without an end it is
  text. With the change the plugin agrees in all 24.
- Run 51911542263, commit 50ffe937: `probe.py` with seed 35396 passed on Windows (Git Bash, PowerShell 5.1 and 7), macOS and Ubuntu. `test_windows.py` passed whole in both PowerShells (836, 573 and 11 checks) and `test_si.py` on macOS (1572). With the
  change taken out, exactly the new checks failed: one in "both" and one in "alone" in each PowerShell, two in bash on Linux. `rest.py` with seed 35399 passed on Windows;
  there the time of a sync was 1.008. That job took 33 minutes, so the limit of a job is 60 now.
- The branch's test files hold every check that main has at 258c17c7; only the lists of repos for a first note got longer.

## The count

`run.yml` in this folder, once, on `koen/project-thread-9hm9ru`, on Windows, macOS and Linux. The base is 0.2.138 (`881a7759`); b is the base with the change of 344; v is b with `variant.patch`; o is the base without the repairs of 328. The run first checks that v is
what lies on the branch. Homes, repos, notes and keys are made up; nothing is logged in and no model takes part.

- **app**, seeds 35301 and 35302: `probe.py`, b against v. Eight kinds of repo with a `CLAUDE.md` in both folders, nine others, one with only front matter, and the 24 forms.
- **rest**, seeds 35311 to 35313: `../worktree-second/rest.py`, o against v, as in 344: 328's random series, and the time of a sync.

## What follows, fixed beforehand

It passes when all of these hold for every system, shell and seed. 1 to 8 are judged by `probe.py`.

1. No rule is missing with v that is loaded with b.
2. With a `CLAUDE.md` in both folders, what a session was given before the save it is given after it, in the worktree, the main folder, a new worktree and a subfolder of each.
3. There the note is in the main folder, is loaded in every one of these places, is there after the worktree is removed, and the reply does not say that it goes.
4. The test sees the fault: with b none of these notes outlives the worktree. If not, the run counts for nothing.
5. In the nine other kinds all is as with b: where the note is, what is loaded, and what the reply says.
6. Ask mode and the secret guard refuse each of 44 changes to the notes file, in the worktree and in the main folder; reading it and commands on other files are free.
7. Beside a `CLAUDE.md` with only front matter `AGENTS.md` stays loaded, after a first note in a worktree and in the main folder; with b it does not.
8. In 24 forms a `CLAUDE.md` counts as one without text exactly where it does for Claude Code.
9. All conditions of 328's probe hold in `rest.py`, as in condition 10 of 344; the time of a sync stays at most 1.10.
10. Beside it, on the same commit: `test_si`, `test_sync` and `test_team` on macOS and in Git Bash, and `test_windows.py` "both", "alone" and "locks" in both PowerShells. Each has to pass. Before the run the test files are compared with main: none of main's checks may be
    missing.

If 1, 2, 3 or 5 to 10 fails, nothing of it is released; 344 stands without it, and the first note stays a named limit. It is judged once. A job that GitHub ends for a reason of its own is run again with the same seed; nothing else is repeated.

## Not tested, and what stays open

- A repo without a `CLAUDE.md`: the first note goes with the worktree, and the reply says so. Row 102 stays open too.
- Another worktree on a branch that has an `AGENTS.md` and no `CLAUDE.md`: it loses its `AGENTS.md` after such a note, as it does today after a repo note in the main folder.
- A `CLAUDE.md` that starts with a byte order mark and then holds only a comment: PowerShell takes it for one without text, Claude Code does not. Seen by reading only.
- An interactive session, whether Claude Code removes a clean worktree at exit, other versions of Claude Code, and a user's own Windows computer.
