# Experiment 328: Notes that were lost or changed without a word

**Released in 0.2.138 without its part for worktrees; the six other repairs were counted again by themselves, see the end.** The plan came to `main` as `dabefb4c`, before the count, then in `dev/drafts/lost-notes/plan.md`. Its scripts and the patch are still in `dev/drafts/lost-notes/`, because a later experiment uses them.

The faults, how to see each one and the repairs stand in [README.md](../../../../dev/drafts/lost-notes/README.md). The change is `variant.patch`, against `ffead965`, the joined 0.2.138. No model takes part; homes, repos, notes and keys are made up.
Its aim is that no note is lost. So that nobody pays for that, nothing that worked may be refused, come out differently or take longer.

## What changes

- A repo note taught in a worktree inside the repo's main folder goes into the main folder's `CLAUDE.local.md`. Git is made to ignore it there. Ask mode watches that file from the worktree too, for shell commands
  (`lib/own.sh`, `win/own.ps1`); before, only file edits were stopped there. These two ship together or not at all.
- A topic file goes away with its last note only when nothing but its title is left. The join of a topic in two folders keeps lines without a date.
- A notes file that cannot be read is not replaced. One that is a link stays a link, and the save goes into the file it leads to.
- Sync leaves a topic alone whose file lost its first line. The team's notes: every changed file is named.

In PowerShell the same holds for the worktree, the user's own lines and ask mode. A closed file was never replaced there, and a save already went through a link; only the removal of the last note took the link away.

## Seen before the plan

Trials on Linux here and in two runs on GitHub's machines. Two conditions, the sixth and the seventh, were worded anew after them, and the first was made stricter when the plan was joined; the others and all numbers are as in the first draft.

- Run 51864120943, seeds 11 and 12 on all three systems. Every condition held but the sixth in Git Bash: the bash of a Windows administrator, which GitHub's user is, reads and writes a file that is closed to them. So the note was saved
  and no line was lost, and the probe had asked for an untouched file. It now asks that every line is still there and that "Saved" is true. In Git Bash the sixth condition therefore cannot show the fault.
- The seventh asked at first that ask mode refuses every such command. Two of 20 it does not see from the main folder either, so the main folder is now the measure (row 95).
- In the same run one new check in `test_windows.py` failed: its folder had a blank in its name, and a `>` into a quoted path with a blank is not seen by ask mode from any folder, as said. The check now uses a path without one.
- Run 51866012312, seed 13 on Windows: everything held, 829 of 829 checks in both PowerShells. r lost something in 9 or 10 of 10 series in each shell. The probe also showed that one part of the PowerShell change did nothing,
  because a save there keeps a link already; it was taken out.
- The checks on macOS and in Git Bash: run 51863652878, all passed (`test_si`, `test_sync`, `test_team`).

## The count

`probe.py` on Windows (Git Bash, PowerShell 5.1 and 7), macOS and Linux, `ffead965` (r) against the change (v), seeds 32801 to 32803, which nobody has used. The run is `run.yml` in this folder, on `koen/project-thread-9hm9ru`.
For each system and seed, and each of its shells:

- Random series of 40 steps: 10 on Windows, 40 elsewhere. Saves in five topics (one of them a link into a dotfiles folder), replacements, removals, undos, repo notes from a worktree that is then removed, lines typed into the files by
  hand, topics that lie in both folders, and in bash session starts that move topics. Every command runs with r and with v from the same files, in random order; the series goes on from what v left.
- Six notes files that are closed to the user.
- Ask mode from a worktree: the usual ways to delete, move, change or write over the main folder's `CLAUDE.local.md`, by its full and its relative path; and 23 or 24 commands that read it or touch other files.
- In bash also 8 random series of two computers on Windows and 30 elsewhere (`dev/test_sync.py`), and 4 or 10 pairs in which one file loses its first line.

A line counts as lost when it is in no notes file any more and the answer does not name it, or when the user typed it. The note of a removed worktree and a link that became a file count too.

## What follows, fixed beforehand

It is released when all of these hold for every system, shell and seed. The probe judges them itself.

1. v loses no line, moves none to another topic's file without naming it, and prints no error.
2. In at least a quarter of the series r loses something. If not, the probe did not test the faults, and the run counts for nothing.
3. No save, removal or undo that r did without a loss is refused by v.
4. Where r loses nothing, both leave the same bytes in every notes file.
5. The median of v's time over r's, command by command, is at most 1.10.
6. In all six files that are closed to the user every line is still there, and "Saved" is said only when the note is in a file.
7. Every command that ask mode refuses from the main folder it refuses from the worktree as well. At most 4 may be missed from both; they are a gap of their own (row 95).
8. No other command is refused by v that r lets through.
9. Every random series of two computers ends as the model in `test_sync.py` says.
10. The median of v's time over r's for those series is at most 1.10.
11. A lost first line deletes nothing on the other computer, in every pair.

Beside it, on the same commit: `test_si`, `test_sync` and `test_team` on macOS, the same in Git Bash, and `test_windows.py` "both", "alone" and "locks" in both PowerShells. Each has to pass. The seventh fault, in the team's notes,
is tested only there.

If 1, 6 or 11 fails the repair that failed stays out, and what is left needs a count of its own. If 7 or 8 fails, the change for worktrees and the one in `own.sh` and `own.ps1` stay out together. If 5 or 10 fails, nothing is released
before it is known what costs the time. A job that GitHub ends for a reason of its own is run again with the same seed; nothing else is repeated.

## Not tested

A real Claude Code session in a worktree, a real sync service, and a user's own Windows computer.

## Result, 2026-12-26: passed

Run 51873370456 on commit `fe16e54d`, seeds 32801 to 32803, nine jobs, 15 pairs of shell and seed; its lines are in `count.txt`. Every condition held in every job. The script checks on the same commit, run 51873370358: 18 of 18 jobs passed.

| Condition | Result |
|---|---|
| 1. lines lost or moved without a word, errors | v: none, in 330 series with 10,881 commands; r lost something in 3,516 of these commands |
| 2. series in which r loses something | 40 of 40 in every job on Linux and macOS, 9 or 10 of 10 in every shell on Windows |
| 3. saves, removals and undos refused | none |
| 4. other bytes where r loses nothing | none |
| 5. time of a command, v over r | the median between 0.986 and 1.006; the limit is 1.10 |
| 6. files closed to the user | v lost no line; r lost lines in 3 of 6 on Linux and macOS |
| 7. ask mode from a worktree | v refuses all 18 commands (20 in PowerShell), r none of them; 2 more are missed from the main folder too (row 95) |
| 8. other commands newly refused | 0 of 24 in every shell and seed |
| 9. random series of two computers | none wrong, of 204, in v or r |
| 10. time of such a series, v over r | the median between 0.972 and 1.052 |
| 11. a lost first line | v kept the notes in all 72 pairs, r in none |

**What the numbers hide**

- Linux and macOS ran the same random series, so there are 210 different ones, not 330. In r a line that is gone in one command is there again in the next, because the series goes on from what v left: 3,516 counts how often r
  would lose something, not how many notes a person loses.
- In PowerShell r loses mostly the notes of a removed worktree. In Git Bash and PowerShell the sixth condition shows no fault in r, as said above.
- The seventh fault, the team's notes, was tested by one script check on each system only.
- A real Claude Code session in a worktree was not run. What stays open is in [README.md](../../../../dev/drafts/lost-notes/README.md).

**What follows:** the change meets the plan for going into 0.2.138, the ask mode part together with the one for worktrees.

**Added after the result, on 2026-12-26:** the part for worktrees, and with it the ask mode part, does not go out as counted. With it more repo notes land in the main folder, and there they hide an `AGENTS.md` from a session in a subfolder or worktree (row 102). A first condition against that, drafted as experiment 332, did harm in the real Claude Code before its count. 332 gets a simpler rule and a new plan, for the version after 0.2.138. The other repairs are not touched by this.

**The second count, on the six repairs alone, 2026-12-26: passed.** Run 51886415946, seeds 32811 to 32813, nine jobs: no line lost in 330 series with 10,928 commands, 10,262 of 10,262 lines taken out on purpose found, nothing that worked refused, a command at the median 0.989 to 1.013 of the time before, and after a lost first line the notes kept in 72 of 72 pairs, in none before. The version without the repairs lost something in 40 of 40 series in bash and 10 of 10 in Git Bash, but in only 1 to 6 of 10 in PowerShell; there it shows that the repairs do no harm, and only in a few cases that they help. Plan, conditions, lines and result: `dev/drafts/lost-notes/without-worktrees.md`.
