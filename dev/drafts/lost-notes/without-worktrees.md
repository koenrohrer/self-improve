# Experiment 328 without its worktree part: the second count, for 0.2.138

328 passed with seven repairs. The first of them, for notes taught in a worktree, is taken out of 0.2.138: in a repo with an `AGENTS.md` it makes the team's rules disappear (experiment 332 has another way). What is released is
therefore not what was counted. This count asks the same of the six repairs that are left, in the joined commit.

## What is compared

v is the joined 0.2.138 without the worktree part, `fa59ff3cd8a628e1fab43ae28d058d4108413e86` on `koen/project-thread-gzlx75`. It also holds 327, 331, 340 and row 101. r is the same commit with the six repairs taken out, by
`without-worktrees.patch`, and nothing else; so all else in the join is alike on both sides.

331 changes `--replace` with words that the file has already. The random series never do that: every note in them has a number of its own. 331 has a count of its own.

## The count

`without-worktrees.yml` in this folder, once, on `koen/project-thread-9hm9ru`: Windows (Git Bash, PowerShell 5.1 and 7), macOS and Linux, seeds 32811 to 32813, which nobody has used. The probe is the one of 328 with `TREES=0`:

- Notes are still taught in a worktree, but that such a note goes with the worktree is not counted, as it is so in 0.2.137.
- Conditions 7 and 8, ask mode in a worktree, are left out.
- **Condition 2 is another one**, set before the count. It only shows that the probe can see a loss. In PowerShell most losses of r were notes of a removed worktree; without them r lost something in 4 and 6 of 10 series in 5.1 and in 2 and 2 of 10
  in 7, where 2 were needed, so chance would decide. Now a line is taken out of the files on purpose after a command, and the same comparison has to find it.
  So in PowerShell this condition no longer shows that the repairs were needed, only that a loss would be seen. The result says for every shell in how many series r lost something.

## What follows, fixed beforehand

0.2.138 takes the six repairs when all of these hold for every system, shell and seed. The numbers are those of `plan.md`.

1. v loses no line, moves none to another topic's file without naming it, and prints no error.
2. Every line that is taken out on purpose is found missing, in at least 10 cases per series on average. In bash r also loses something in at least a quarter of the series, as before. If not, the run counts for nothing.
3. No save, removal or undo that r did without a loss is refused by v.
4. Where r loses nothing, both leave the same bytes in every notes file.
5. The median of v's time over r's, command by command, is at most 1.10.
6. In all six files that are closed to the user every line is still there, and "Saved" is said only when the note is in a file.
9. Every random series of two computers ends as the model in `test_sync.py` says.
10. The median of v's time over r's for those series is at most 1.10.
11. A lost first line deletes nothing on the other computer, in every pair.

The script checks run on the joined commit with the release, as always. The repair in the team's notes is tested only there.

If 1, 6 or 11 fails, the repair that failed stays out, and what is left needs a count of its own. If 5 or 10 fails, nothing is released before it is known what costs the time. A job that GitHub ends for a reason of its own is run again
with the same seed; nothing else is repeated.

## Seen before the plan

- Run 51879336876 on Windows, seeds 21 and 22, with `d69d4447` and the old condition 2: every condition held in all three shells.
- Run 51880750044 on Windows, seed 25, with `fa59ff3c`, `without-worktrees.patch` and this probe: every condition held in all three shells, and every line taken out on purpose was found.
- On Linux here with `fa59ff3c`, seed 24, 16 series: every condition held; 515 lines taken out on purpose, 515 found.
- One correction before the count, for condition 9. With seed 31001 a series of two computers was called wrong, in r and in v alike: both computers held the same notes and named the same conflict, but not the same version of it first.
  `test_sync.py` compared the two lines as text at the end of a series; at every other step it already leaves the order out. Now it does so at the end too (`named`). Another version, another topic or a missing conflict is still found.
  After it that seed and 110 others were in order on Linux, with v.

## Not tested

What `plan.md` names, and the worktree part itself.

## Result, 2026-12-26: passed

Run 51886415946 on commit `86d5c9b9`, seeds 32811 to 32813, nine jobs, 15 pairs of shell and seed; its lines are in `count-without-worktrees.txt`. That commit holds the files of `f69d42b1` on `main` and the run file. Every condition held
in every job: 117 lines, none of them a failure.

| Condition | Result |
|---|---|
| 1. lines lost or moved without a word, errors | v: none, in 330 series with 10,928 commands |
| 2. lines taken out on purpose | 10,262, all found, 28 or more per series on average in every shell |
| 3. saves, removals and undos refused | none |
| 4. other bytes where r loses nothing | none |
| 5. time of a command, v over r | the median between 0.989 and 1.013; the limit is 1.10 |
| 6. files closed to the user | v lost no line; r lost lines in 3 of 6 on Linux and macOS, in none on Windows |
| 9. random series of two computers | none wrong, of 204, in v or r |
| 10. time of such a series, v over r | the median between 0.981 and 1.037 |
| 11. a lost first line | v kept the notes in all 72 pairs, r in none |

In how many series r, the version without the repairs, lost something:

| Seed | bash, Linux and macOS | Git Bash | PowerShell 5.1 | PowerShell 7 |
|---|---|---|---|---|
| 32811 | 40 of 40 | 10 of 10 | 1 of 10 | 6 of 10 |
| 32812 | 40 of 40 | 10 of 10 | 6 of 10 | 5 of 10 |
| 32813 | 40 of 40 | 10 of 10 | 4 of 10 | 3 of 10 |

**What the numbers hide**

- PowerShell shows little of the faults: r lost something in 1, 12 and 7 commands in 5.1 and in 7, 6 and 5 in 7, of about 310 each. Under the old second condition, 2 of 10 series, the first seed in 5.1 would have made the run count for
  nothing. The condition was changed before the count, for that reason. So here the count shows that the repairs do no harm in PowerShell, and only in a few cases that they help.
- Linux and macOS ran the same random series, so there are 210 different ones, not 330.
- Since `fa59ff3c` the joined 0.2.138 has changed in `lib/try.sh`, `win/try.ps1` and a text of the notes page (seen at `c30915d`), not in the files of these repairs.
