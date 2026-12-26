# Experiment 355: rules in `AGENTS.md` that a repo note keeps out (rows 102 and 109)

Once a session's folder, or one further up, holds a `CLAUDE.local.md`, Claude Code loads no `AGENTS.md`. The line `@AGENTS.md` at the top of a new notes file brings it back only in the folder of that file. In a subfolder, and in a worktree inside the repo, the team's rules are gone after the first repo note, and nothing says so.

## What changes

`variant.patch`, and `checks.patch` with the script checks, on the join `39bc2091` with the change of 354.

**At the start of a session the plugin gives the missing rules itself** (`agents_back` in `lib/session-start.sh`, `Agents-Back` in `win/si.ps1`, 38 and 24 lines). It gives what Claude Code would load without the notes, and only where notes are the reason. Its rule, read off the real Claude Code 2.1.358 with marks in ten places of a repo:

- `AGENTS.md` and `.claude/AGENTS.md` count in the session's folder and in every folder above it, also above the repo.
- One `CLAUDE.md` or `.claude/CLAUDE.md` with text in these folders, and none of them is loaded.
- In a worktree inside the repo all folders between the worktree and the main folder are passed over, the main folder too, except for `CLAUDE.local.md`.

It holds for notes files made before the change as well, and nothing in the repo is touched.

## The open points

- **Rules that came twice:** the first draft also looked into the folders between the worktree and the main folder. Now each comes once.
- **Long files:** Claude Code cuts what a hook says at 10,000 characters. Up to 4,000 characters are given in all; a file that does not fit is named, with the request to read it before the first task. With the team's shared notes at their longest the whole stays under 9,500.
- **PowerShell** gives the same text.
- **Cost:** nothing where nothing is missing but the look for files. At each start of a session, medians of 24 in the second trial: in bash on Linux 1 ms, in Git Bash up to 7, in PowerShell 7 up to 34 and in 5.1 up to 35, where the start itself takes 25, 160, 430 and 375. Where rules are missing, their text and about 170 characters.
- **Nothing where nothing is missing:** the plugin is silent without notes, beside a `CLAUDE.md` that counts, and when the user has set which files load.

## Compared with a sentence in the reply

The simplest other way is to save the note and have the reply say which `AGENTS.md` no longer loads, and name the setting `claude-md-and-agents-md` (`/config`, Project instructions). That is one line in each shell.

| | The sentence | This change |
|---|---|---|
| Rules missing, in 160 sessions of 40 random repos with notes | 75 until the user acts (seed 35597); with the setting 0 in the two repos tried | 0 |
| Notes files that are there already | nothing is said | repaired |
| Worktrees made later | only with the setting | repaired |
| What else changes | the setting is for all repos: one with a `CLAUDE.md` then loads its `AGENTS.md` files too, 4 to 7 files where it was 1 in the repo looked at. In the repo's own settings it had no effect | nothing |
| Agents that Claude starts | not tried | not given |
| Code | 2 lines | 63 lines |
| How sure is it that a model follows it | loaded as always | not known: it stands in the text of a hook |

The change is the better one if a model follows rules from there as well. That is the one thing this count cannot show.

## Seen before the plan

- Linux, the real Claude Code: 45 repos with notes in one of five places and a `CLAUDE.md` in one of eight or none, and 80 drawn at random: exactly the missing rules, each once.
- Run 51921060742, first trial, 13 of 14 jobs: 40 random repos on Windows, macOS and Linux, right in every shell; `test_windows.py` in both PowerShells and `test_si.py` on macOS and in Git Bash passed. It failed on Windows on two points: PowerShell took 0.15 seconds longer at each start, because it followed links in every folder, and
  5,000 characters were too many. The probe also measured the team's notes wrongly there.
- Run 51922778056, second trial, commit 27599f4c, 3 of 3 jobs, on Windows alone: all conditions held with seed 35596, and "both" passed in each PowerShell (834 checks). On Linux seed 35597 passed. On macOS the shortened text was not run.
- With the change taken out, the new checks fail in each PowerShell.

## The count

`run.yml` in this folder, once, on `koen/project-thread-9hm9ru`. b is the join with 354, v is b with `variant.patch`; the run first checks that v is what lies on the branch. Homes, repos, rules and notes are made up; nothing is logged in and no model takes part.

- **app**, seeds 35501 and 35502, on Windows (Git Bash, PowerShell 5.1 and 7), macOS and Linux: `probe.py`. 40 repos drawn with the seed, each with sessions in the main folder, a subfolder, a worktree and a subfolder of that; seven sizes of files, with and without the team's notes; whole sessions with the plugin after a first note; and the time.
- **Script checks:** every job of `.github/workflows/checks.yml` beside it, on the same commit, copied to `checks-355.yml` for that push with this branch in `push`, and with `dev/test_sync.py` as on `main` in 331f4c77.

## What follows, fixed beforehand

It passes when all of these hold for every system, shell and seed. 0 to 5 are judged by `probe.py`.

0. The test sees the fault: without the change rules are missing in at least a fifth of the sessions. If not, the run counts for nothing.
1. The plugin gives exactly the rules that Claude Code gave before the notes and does not give after them, each once.
2. Where nothing is missing it says nothing of it.
3. Up to 4,000 characters come whole, a file that does not fit is named, the team's notes are still there, and the whole stays under 9,500 characters.
4. In whole sessions, after a first note in the main folder, the rules and the note are loaded in the main folder, a subfolder and a worktree. Without the change they are not.
5. The start of a session takes at most 60 ms longer, by the median of 24 pairs. (The trials used a tenth or 15 ms. That was met, but in PowerShell 5.1 by 2 ms only; 60 ms once in a session is still not felt.)
6. Every job of the script checks passes, except `docs`, which may fail by the number of checks in the changelog only. A crash of Git Bash itself (row 104) is excused once: only when a failed check of `test_sync.py` prints `no answer, exit code 2147483652`. That job is run again whole, once, and then has to pass.

If one fails, nothing is released and both rows stay named limits. It is judged once. A job that GitHub ends for a reason of its own is run again with the same seed; nothing else is repeated.

**Passing is not enough for a release.** Before that it takes the owner's yes to real sessions, or his word to release without them.

## Real sessions, not started

The question is whether a model follows a rule as well when the plugin gives it as when Claude Code loads it. Made-up repos, a task that the rule touches but does not name, half of the sessions with the rule loaded and half with it given.

- **48 sessions,** 24 on each side, find a big difference only: 95% against 65%, in about four of five tries.
- **About 280,** 140 on each side, would find 95% against 85%.

48 are my suggestion: a small difference is still much better than rules that are missing altogether.

## Not tested, and what stays open

- Agents that Claude starts get their own beginning and not this text.
- An `AGENTS.md` in a subfolder that Claude Code loads later, when it opens a file there.
- When the user has allowed files from outside the folder, `@AGENTS.md` in the main folder's notes works in a subfolder too, and the rules come twice.
- PowerShell does not follow links here: where a folder of the repo is a link, it can say nothing or too much.
- The reply to a note still says that an `AGENTS.md` above the repo no longer loads. With this change it is given.
- An interactive session, other versions of Claude Code, and a user's own Windows computer.
