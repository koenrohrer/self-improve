# Experiment 344: Repo notes from a worktree, and an empty `CLAUDE.md`, second attempt

**Released in 0.2.139. The patch is the one of experiment 332, in `E332-set/`.** The plan was on `main` before the count, first written in `31aa36d0`, then in `dev/drafts/worktree-second/plan.md`. Its scripts and patches now lie in `E344-set/`, as they were; where they name a path, it is the old one.

**This is a second attempt after a failed one.** 332 failed on 2026-12-26: 1 of 15 jobs, on 1 of 10 conditions. On Windows with one of three seeds a random series of two computers that sync took 1.134 times as long, by the median of 8 pairs, and
1.10 is allowed. Everything else held. The change is the same, the limit is the same; what is new is how that one time is measured. If this attempt fails, the change is dropped in this form.

## Why the same change may be counted again

- The time was measured directly afterwards, on two Windows machines: over 64 pairs v takes 0.997 of the time of o, 95% range 0.988 to 1.008.
- The measurement of 332 has a skew that can be named. The last of its 8 series ran while the other cores were idle, so whichever version came second there looked fast: with the same version on both sides one or two of the 8 pairs stood near 1.4 in
  every round of two of the three seeds.
- What does not hold: that the same version against itself passed 1.10 there. It did not, in 16 rounds and 8 blocks (at most 1.083), while the change did in 2 of 19 rounds. That can be chance (0.29).

All of this is in `../worktree-agents/plan.md`.

## What changes

`../worktree-agents/variant.patch`, unchanged, against 0.2.138 (`881a77596b4beb4b6a87674c566db60ce6acf32c`). What it does, and its price, stand in the plan of 332. Its script checks are `../worktree-agents/checks.patch`.

## How the time of a sync is measured now

`sync_even.py`. Fixed beforehand:

- 24 series on Windows, 30 on macOS and Linux.
- **Each series runs in both orders**, once with r first and once with v first: four runs. All these pairs are shuffled by the seed, so neither version has a place of its own.
- **All cores stay busy until the last measured run ends**, with series that are not measured. So no run has the machine to itself.
- **One ratio per series:** the two times of v together over the two times of r together. The median of these ratios counts.
- Every single time is written into the log.

Both versions come first equally often, in the same series, on an equally busy machine: that is why the layout favours neither.

## Seen before the plan

Run 51897636757, seeds that are not used again; four Windows machines and a Mac, 24 series each:

| Compared | Windows | macOS |
|---|---|---|
| v against itself | 1.008, 1.019, 0.997, 1.010 | 1.001 |
| v against o | 1.005, 1.012, 1.011, 1.005 | 1.029 |
| v, 17% slower on purpose, against v | 1.134, 1.141, 1.139, 1.144 | not run: its bash has no clock for this |

- Drawn again and again from the single ratios, a median of 24 of the same version lies between 0.979 and 1.043 in 99.8% of the draws, and never past 1.10. One of the version
  that is slower on purpose lies between 1.122 and 1.159, and always past 1.10.
- The slowdown is made by `slow.py`: at its end every command goes on working for a share of the time it took. As the rest of a series is not slowed, 17% came out as about 1.14, and as 1.15 on Linux here. The count uses 20%, to be between
  1.15 and 1.20. 20% itself was not tried on Windows.
- In the same run `rest.py` with seed 34499 and `probe.py` with seed 34301 passed on Windows, in Git Bash and PowerShell 5.1 and 7; there the time of a sync was 0.990.

## The count

`run.yml` in this folder, once, on `koen/project-thread-9hm9ru`, on Windows, macOS and Linux. b is 0.2.138; r is b with the worktree part as 328 counted it; v is b with the change; o is b without the other repairs of 328. The run first checks
that v is what lies on the branch.

- **app**, seeds 34401 and 34402: `../worktree-agents/probe.py`, as in 332, with the real Claude Code 2.1.358 and a stand-in for the model's server.
- **rest**, seeds 34411 to 34413: `rest.py`, o against v. That is what 332 ran, but for the time of a sync.
- **time**, seeds 34421 to 34423: v against itself on all three systems, and v against the version that is slower on purpose on Windows and Linux; 24 series each.

## What follows, fixed beforehand

It passes when all of these hold for every system, shell and seed.

1. to 9. Conditions 1 to 9 of 332, word for word as in `../worktree-agents/plan.md`.
10. All conditions of 328's probe hold in `rest.py`, with the limits in `evals/analysis/experiments/300-399/E328-notes-lost-without-a-word.md`. The time of a sync is measured as said above, and its limit stays 1.10.
11. The measurement can be trusted: v against itself is between 1/1.10 and 1.10 in all 9 jobs, and the version that is slower on purpose is past 1.10 in all 6. If not, the count says nothing.
12. Beside it, on the same commit: `test_si`, `test_sync` and `test_team` on macOS and in Git Bash, and `test_windows.py` "both", "alone" and "locks" in both PowerShells. Each has to pass.

- **If 1, 2, 4 to 10 or 12 fails, the change is dropped in this form.** Rows 88, 94 and 103 stay open, and nobody counts this patch a third time. An empty `CLAUDE.md` (row 103) may then be repaired by itself, as another change with a plan of its own.
- If 3 or 11 fails and all others hold, the count says nothing: the change is not released by it, and not dropped by it either. What then happens is asked before anything runs again.
- It is judged once. A job that GitHub ends for a reason of its own is run again with the same seed; nothing else is repeated.

## Result, 2026-12-26: passed

Runs 51904021453 (the count, 24 of 24 jobs) and 51904021441 (the script checks, 18 of 18), both on d758c024. Conditions 1 to 11 were judged once and no job of theirs was run again; **condition 12 was judged in two steps**, see below. Every condition and every single pair is in `count.txt`; the log of a job on GitHub has the rest.

- **No line lost.** In 330 random series the change lost none and moved none without a word. 0.2.138 without the repairs of 328 lost some in every shell: in all 240 series on macOS and Linux, all 30 in Git Bash, 25 of 30 in PowerShell 5.1 and 23 of
  30 in PowerShell 7.
- **Rules and notes in the real Claude Code** (2.1.358, with a stand-in for the model): conditions 1 to 9 held in every shell, with both seeds.
- **The time of a sync** (condition 10, at most 1.10), and the check of the measurement (condition 11), as medians for the three seeds:

| | Windows | macOS | Linux |
|---|---|---|---|
| the change against the version without it | 1.005, 1.021, 1.008 | 1.011, 0.982, 0.994 | 1.010, 1.004, 1.001 |
| the change against itself | 0.999, 0.996, 0.993 | 0.981, 1.000, 1.009 | 1.006, 1.001, 0.994 |
| the change, 20% slower on purpose, against itself | 1.163, 1.163, 1.156 | not run | 1.169, 1.173, 1.170 |

- The time of a save, removal or undo: 0.979 to 1.011.

**Condition 12 was completed after the count.** The `dev/test_windows.py` on the branch came from an older state than 0.2.138 and lacked two things that main's has: the check for row 101 (ask mode, a command that runs in the notes' folder and
names only `rules/...`), and in the random series of "both" the corrections into words that the file has already. So the PowerShell checks beside the count asked less than they had to. This was noticed after the result was written, while
the next change was being prepared, not by the count. Both were put back, `plugin/` stayed byte for byte that of d758c024, and `test_windows.py` ran once more, whole and once, in PowerShell 5.1 and 7:

| Part | Run | Result |
|---|---|---|
| both 5.1, both 7 | 51909411121, on 4f27ffa8 | 832 of 832 each |
| alone 5.1, alone 7 | 51909411121, on 4f27ffa8 | 570 of 570 each |
| locks | 51909453395, on 1207a4d7 | 11 of 11 |

No other test file was behind: against main, only `test_si.py` and `test_windows.py` were changed. Three lines of main are altered there, all on purpose. In each file the list of repos for a first note got cases with an empty `CLAUDE.md`, and
keeps all of main's; the name of a count in `test_windows.py` says 7 where it said 4. `../worktree-agents/checks.patch` had the same fault, and is the corrected one now.

**Judged a second time** on 2026-12-26 by the session that joins, from the logs of both runs: the same result, passed.

- What was counted is 0.2.138 with `variant.patch` and nothing else under `plugin/`; the job and the scripts are those of the plan.
- The medians of the sync times were counted again from the single times in the log, which have one decimal. They agree to 0.01: every version against itself lies between 0.980 and 1.009, and the one that is slower on purpose between 1.156 and 1.179, past 1.10 in 6 of 6 jobs. Single series vary far more, from 0.77 to 1.49 for the same version on macOS, so only the median says something.
- 330 series: 40 in each of six jobs on macOS and Linux, 10 for each of three shells in each of three jobs on Windows. No line was lost in any with the change.
- Condition 12 may be completed this way, and the count is not void: conditions 1 to 11 do not use `test_windows.py`, the gap was found by comparing files and not because of a result, and the checks ran once and whole on the same `plugin/`. `checks.patch` gives exactly the two test files that ran, and no other line of main's is missing in them.

This is the second attempt at what failed in 332, which stays recorded as failed. What was changed in between is the way a sync is timed, not the change, and not the limit. The change can go into the version after 0.2.138; its patches are
`../worktree-agents/variant.patch` and `checks.patch`. They were counted on 0.2.138, so on a later join the script checks have to run again.

## Not tested

What the plan of 332 names: an interactive session, whether Claude Code removes a clean worktree at exit, what a model makes of the new sentence, other versions of Claude Code, and a user's own Windows computer. Row 102 stays open.
