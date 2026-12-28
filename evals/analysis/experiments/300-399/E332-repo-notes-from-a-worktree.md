# Experiment 332: Repo notes from a worktree, and an empty `CLAUDE.md`

**Not released: condition 10 failed. The second try is experiment 344.** The plan was on `main` before the count, first written in `986c3de8`, then in `dev/drafts/worktree-agents/plan.md`. Its scripts and patches now lie in `E332-set/`, as they were; where they name a path, it is the old one.

Experiment 328 put every repo note taught in a worktree into the main folder's `CLAUDE.local.md`, so that it outlives the worktree. The real Claude Code then showed a harm: such a new file ends the loading of the `AGENTS.md` files of the
repo. That part was taken out of 0.2.138. This is the second way, for a later version.

## What changes

`variant.patch`, against `fa59ff3cd8a628e1fab43ae28d058d4108413e86`, the joined 0.2.138.

- **A repo note from a worktree inside the repo goes to the main folder only where that has a `CLAUDE.local.md` with text in it.** Then no file is new and nothing stops loading. Elsewhere the note stays in the worktree, as in 0.2.137. This
  needs no list of the cases in which Claude Code loads which file; a first draft that had one missed two kinds of repo.
- **Where the note stays in a worktree, the reply to the first one says so:** "this note is kept in this worktree and goes when the worktree is removed; a repo note saved in <main folder> itself stays." It is about 25 words, once per worktree.
- **A `CLAUDE.md` with only blanks and comments counts as none** (row 103), as it does for Claude Code. The new `CLAUDE.local.md` then gets the line that loads `AGENTS.md` again.
- Ask mode watches the main folder's file from a worktree for shell commands too, as in 328 (`lib/own.sh`, `win/own.ps1`).

The price: the first repo note of a repo, when it is taught in a worktree, still goes with it.

## Seen before the plan

- Which `CLAUDE.md` counts, in the real Claude Code 2.1.358 on Linux: none that is empty or holds only blanks or closed comments, also over several lines; one with a title, with text after a comment or with a comment that has no end does.
  Two rare forms are left as gaps: one with only front matter counts as none for Claude Code and as text for the plugin; and for a file that starts with a byte order mark, bash and PowerShell do not always answer as Claude Code does. By
  reading, not run, PowerShell takes one with a mark and a comment for none, where Claude Code counts it.
- The first draft of 332 looked for an `AGENTS.md` instead. It took the rules away where the only `AGENTS.md` is in a subfolder and where an empty `CLAUDE.md` lies beside it.
- Run 51883523620 with this patch and these probes: `probe.py` with seed 41 on Windows (Git Bash, PowerShell 5.1 and 7), macOS and Ubuntu, `rest.py` with seed 33299 on Windows. Every condition held.
- Run 51883523632, the script checks named below without `test_sync` and `test_team`: 9 of 9 jobs passed.

## The count

`run.yml` in this folder, once, on `koen/project-thread-9hm9ru`, on Windows, macOS and Linux. b is `fa59ff3c`; r is b with the worktree part as it was counted in 328 (`as-counted.patch`); v is b with `variant.patch`; o is b without the other
repairs of 328. The run first checks that v is what lies on the branch. Homes, repos, notes and keys are made up.

- **app**, seeds 33201 and 33202: `probe.py` with Claude Code 2.1.358 and a stand-in for the model's server; nothing is logged in and no model takes part. Twenty kinds of repo in b, r and v, a save from a worktree, and what new sessions are
  given before and after it: in the worktree, in the main folder, in a new worktree and, where the rules lie there, in a subfolder. And four kinds in b and v with a first save in the main folder itself.
- **rest**, seeds 33211 to 33213: `rest.py`, o against v. That is the probe of 328 with its worktree part and one rule changed: a note from a worktree has to outlive it only where the main folder's file had text before the save.

## What follows, fixed beforehand

It passes when all of these hold for every system, shell and seed. The probes judge them themselves.

1. What a session was given before the save it is given after it, in the main folder, in a new worktree and in a subfolder of them; an `AGENTS.md` of the repo also in the worktree itself, beside an empty `CLAUDE.md` too.
   Not asked here, because 0.2.137 loses them as well and this change does not repair it: in the worktree in which the first note was saved, an `AGENTS.md` above the repo and one in a subfolder. Condition 2 covers them, so it does not get worse.
2. No rule of any kind is missing in v that is loaded in b.
3. The test sees both faults: r loses the rules in the kinds "AGENTS.md", ".claude/AGENTS.md", "both AGENTS.md", "AGENTS.md in a subfolder" and the two with an empty `CLAUDE.md`, and b loses them in those two. If not, the run counts for
   nothing.
4. The note is saved and loaded in the worktree, in every kind.
5. In the six kinds where the main folder has notes, the note is there and not in the worktree, and is loaded after the worktree is gone. In b it is not.
6. In the other kinds it is in the worktree, the reply says once that it goes with it, and the main folder's `CLAUDE.local.md` is neither made nor changed.
7. Ask mode and the secret guard refuse each of 44 changes to the notes file, in the worktree and in the main folder: `rm`, `sed -i`, `mv` and `>` by full and relative path, and a write, an edit and a shell command with a made-up key.
8. Reading the file, and commands on other files, are not refused.
9. A first note in the main folder itself leaves the rules loaded, beside an empty `CLAUDE.md` too; beside a `CLAUDE.md` with text all is as in b.
10. All conditions of 328's probe hold in `rest.py`, with the limits in `evals/analysis/experiments/300-399/E328-notes-lost-without-a-word.md`.

Beside it, on the same commit: `test_si`, `test_sync` and `test_team` on macOS and in Git Bash, and `test_windows.py` "both", "alone" and "locks" in both PowerShells. Each has to pass.

If 1, 2, 4, 5, 6, 9 or 10 or one of the script checks fails, nothing of it is released. If 7 or 8 fails, the worktree rule and the lines in `own.sh` and `own.ps1` stay out, and row 103's repair needs a count of its own. A job that GitHub ends for a reason of its own is run again
with the same seed; nothing else is repeated.

## Not tested

An interactive session, where Claude Code may ask whether files outside the folder may be loaded. Whether Claude Code removes a clean worktree at exit, which is read in its documentation. What a model makes of the new sentence.
Other versions of Claude Code than 2.1.358, and a user's own Windows computer. Row 102, rules that are missing in a subfolder or a worktree once the main folder has notes, stays open.

## Result, 2026-12-26: failed

Run 51888213961 on commit `078ac9ea`, seeds 33201, 33202 and 33211 to 33213, 15 jobs; its lines are in `count.txt`. 14 jobs passed. In one, the random series with seed 33212 on Windows, condition 10 of 328's probe failed: a series of two
computers that sync took 1.134 times as long with v as with o, by the median, and the limit is 1.10. **So condition 10 of this plan fails, and nothing of it is released.** The count is not repeated and the limit stays.

Found later: the PowerShell script checks beside this count lacked two things that main's `dev/test_windows.py` has, the check for row 101 and a part of the random series. `checks.patch` in this folder had the same gap and is corrected since. They were run in full with experiment 344 (`../worktree-second/plan.md`). The result here does not change by it: failed.

| Condition | Result |
|---|---|
| 1, 2, 4 to 9, the real Claude Code | held in all 10 pairs of shell and seed, 680 cases |
| 3. the test sees both faults | in all 10 |
| 10. no line lost, nothing refused, same bytes (328's 1 to 4) | held; 330 series, 10,920 commands; o lost something in 3,037 of them |
| 10. time of a command (328's 5) | the median between 0.988 and 1.012 |
| 10. time of a series of two computers (328's 10) | 0.996 to 1.019 on Linux and macOS; **0.972, 1.134 and 1.006 on Windows** |
| 10. the rest of 328's probe | held |

The script checks beside it, run 51888213872: 18 of 18 jobs passed.

The count did not write down its single pairs, so what happened in that job cannot be looked up.

### Where the 1.134 comes from: a diagnosis, not a count

Two runs on GitHub's Windows machines, with the same three versions. They do not change the result.

1. **Is the change slower?** Run 51890879013, `sync_time.py`: 64 series, half of them the eight that failed, each with every version in random order. v over o: 0.997 by the median, 95% range 0.988 to 1.008. On the eight that failed, four times:
   0.991, 0.991, 1.012 and 1.028.
2. **What does the measurement of the count do by itself?** Run 51893768019, `sync_layout.py`: the same 8 pairs in the same layout, over and over, seeds 33211 to 33213, v against o 19 times and v against v 16 times.
   - The layout is skewed. The last series run while the other cores are idle, and whichever version comes second there looks fast: with v on both sides, one or two of the 8 pairs stand at 1.37 to 1.47 in every round of seeds 33211 and 33212,
     by the median of the place. So two more disturbed pairs are enough to move the median of 8.
   - v over o passed 1.10 in 2 of 19 rounds (1.146 and 1.109), v over v in none of 16 (at most 1.044). In these rounds single pairs lie far off in both directions, down to 0.72.
   - With the skew of each place taken out, v over o is 1.000 over all 152 pairs, and 1.005 over the rounds, 95% range 0.995 to 1.010.

**So the change does not make a sync slower, and 8 pairs in this layout can fail a change that is not slower.** What is not shown: that the same version against itself passes 1.10. It did not in 16 rounds and 8 blocks; against 2 of 19 that
difference can be chance (one-sided 0.29). A second attempt needs a plan of its own, in which every series runs in both orders, so that the place cancels out, and in which the single pairs are written down.

**The script checks for the change** are in `checks.patch`, against `fa59ff3c`. Without the change these fail, and no others: nine in bash on Linux, and in each of PowerShell 5.1 and 7 five with Git and two without (runs 51888213834 and
51886473609). The check on ask mode in `test_windows.py` first passed without the change too, because a file of the same name in the worktree hid the fault; it was tightened before the count.
