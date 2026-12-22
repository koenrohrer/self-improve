# Experiment 199: in time on Windows, third attempt

Written and committed, with the variant patch and the probe, before the counted run. The declared third attempt after experiments 197 and 198.

## Question

As in 198, for four faults of 0.2.118 on Windows: a request with a very long paste is answered too late; the guard's refusal of a very long text comes too late; Windows line ends are not stripped from a notes file; and the script gives the
current folder a name only Git Bash knows.

## Arms

- **r:** 0.2.118. **v:** `E199-variant.patch`: the variant of 198, and for a folder that Git Bash does not name after its drive (`/tmp/...`, `/usr/...`) the name is asked from Git Bash itself (`pwd -W`, about 12 ms, only in that case). Nothing of
  the folder's name changes outside Windows.

## Seen before the plan

All counts of experiments 197 and 198, and one look at a Windows machine that showed the cause: the temp folder under its short name is `/tmp/...` in Git Bash, under its full name `/c/Users/...`.

## Counting

`E199-probe.py`: 198's, with the folder's name looked at under both spellings. SEED 1991, 1992 and 1993 on GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15 and on the user's Mac: 12 runs.

## What follows, fixed beforehand

**Released as 0.2.119** if all of these hold on every system and seed:
1. every timed request is answered within 5 seconds and every timed text by the guard within 10; an answer of the guard after 6.9 seconds or more has to be a refusal (a machine that gets to the end of the text may let it through: it holds no secret);
2. all 40 short requests get the same line as from r, and so do all 16 long ones with a statement at the start or at the end;
3. all 8 clean long notes are let through and all 8 with a secret refused;
4. no line of the file with Windows line ends has a stray blank, and the page names the current folder in a form the system knows, under both spellings;
5. every script check passes on Ubuntu, macOS, the user's Mac and Windows. A check that cannot apply on Windows says why in a comment. The count of the checks in the changelog is written with the release and is left out here.

The release text is written by a script that reads the verdict and stops unless all 12 runs hold.

## What this cannot show

As in 197 and 198: a statement or a wish to pause saving in the middle of a paste of more than 40,000 characters gets no reminder; a server is not a laptop with a virus scanner; no session was run.

## Result

Run on 2026-12-21 on GitHub's machines (run 50928841970) and on the user's Mac, after the plan was pushed (`data/e199_in_time_on_windows.json`). On Windows a request with 480 KB is answered in at most 3.0 seconds (14.9 to 20.6 with r), and the
guard answers for 400 KB within 7.0 (13.5 to 16.7 with r). In all 12 runs: every line for a request as before, 8 of 8 and 8 of 8 long notes, no stray blank, and the folder named in a form the system knows, under both of its names. Script checks: 985 on Ubuntu,
978 with bash 3.2, 942 on Windows; the guard's 256 everywhere, 256 on Windows.

All five conditions hold: released as 0.2.119.
