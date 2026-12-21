# Experiment 197: in time on Windows, and Windows line ends

Written and committed, with the variant patch and the probe, before the counted run. Item 19 of `dev/IMPROVEMENTS.md`.

## Question

The first runs on a Windows machine (GitHub's, Git Bash) showed three faults of 0.2.118. Do three small changes remove them, and change nothing else?

1. The hook of a request takes 10 to 14 seconds for a paste of 480 KB. Claude Code stops it after 5, and the request goes without the plugin's line.
2. The guard refuses a text with thousands of passwords after 9 to 17 seconds. It is stopped after 10, and the write goes through.
3. A notes file with Windows line ends shows a stray blank at the end of each line on the notes page: inside `L+=(...)` Git Bash drops the `\r` out of the pattern that should strip it.

## Arms

- **r:** 0.2.118. **v:** `E197-variant.patch`. Of a request over 40,000 characters only the first and the last 16,000 are looked at (session and folder are still read from the whole input); the guard looks at the clock at every
  finding and not only between parts of 6,000 characters; the line is stripped first and added to the list then, in both scripts.

## Seen before the plan

Timings with an early form of v on one Windows machine: 1.4 seconds for the request, 6.7 for the guard. One run of the probe on the user's Mac with a throwaway seed: all of it as asked for below. An earlier form of the first
change cut the whole input and could lose the folder's name, and with it "never save in this repo"; the security review of the branch found that, it was changed, and a new check fails on the old form.

## Counting

`E197-probe.py` with SEED 1971, 1972 and 1973 on GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15 and on the user's Mac: 12 runs.

## What follows, fixed beforehand

**Released as 0.2.119** if all of these hold on every system and seed:
1. every timed request is answered within 5 seconds, and the guard refuses every text full of passwords within 10;
2. all 40 short requests get the same line as from r, and so do all 16 long ones with a statement at the start or at the end;
3. all 8 clean long notes are let through and all 8 with a secret refused;
4. no line of the file with Windows line ends has a stray blank;
5. every script check passes on Ubuntu, macOS and the user's Mac, and on Windows, where a check that cannot apply says why in a comment.

## What this cannot show

A statement in the middle of a paste of more than 40,000 characters no longer gets the reminder, nor does a wish to pause saving that stands there; Claude itself still reads the whole request. GitHub's machine is a server, not a laptop with a virus
scanner. No session was run, and none on Windows. Windows without Git Bash is item 2 of the list.

## Result

Run on 2026-12-21 on GitHub's machines (run 50925501910) and on the user's Mac, after the plan was pushed (`data/e197_in_time_on_windows.json`). **Not released: conditions 1 and 5 do not hold.**

- Condition 1: on Windows a request with 480 KB was answered in at most 2.3 seconds (17.0 to 20.5 with r) and the guard in at most 7.1 (14.1 to 18.1 with r). But on one Ubuntu machine (seed 1973) the text of 100 KB
  was not refused: the machine had checked all of it before the seven seconds were over and rightly found no secret. The condition asked for a refusal every time, which was the wrong thing to ask.
- Conditions 2, 3 and 4 hold in all 12 runs: every answer the same as before, 8 of 8 and 8 of 8 long notes, no stray blank (7 of 7 lines with r on Windows).
- Condition 5: 936 of 941 on Windows. Three of the misses cannot apply there. Two show a fourth fault: called without a folder, the script takes Git Bash's own name for it (`/c/Users/...`), while the hooks are given `C:/Users/...`, so the notes page is
  built again for nothing after the next turn and names the repo's file in a form Windows does not know.

Experiment 198 is the declared second attempt.
