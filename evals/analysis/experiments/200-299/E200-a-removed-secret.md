# Experiment 200: a secret taken out of the notes is gone

Written and committed, with the variant patch and the probe, before the counted run.

## Question

Whoever takes a note out because it holds a secret expects the value to be gone. Up to 0.2.119 the note command copies the whole old line into the change log and repeats it in its reply, on `--remove` and on `--replace`. Is the value gone from
every file and from the reply when the command asks the secret guard about the old line first?

## Arms

- **r:** 0.2.119. **v:** `E200-variant.patch`: a line the guard would refuse is written to the log, and named in the reply, as "(not repeated: the line looked like it contained ...)".

## Seen before the plan

The fault itself, by hand, and one trial with SEED 7 on the user's Mac: of 48 made-up secrets the guard knew 42; r left all 42 in a file and in the reply, v none; 24 of 24 ordinary notes gave the same log and reply. Three new script checks, two
of which fail on r. That seed is not counted.

## Counting

`E200-probe.py`, SEED 2001, 2002 and 2003, on GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15 and on the user's Mac: 12 runs. Each plants 48 made-up secrets of four kinds in four wordings, takes the note out or replaces it, and then
looks for the value in every file under the home folder and in the reply. 24 ordinary notes go the same way.

## What follows, fixed beforehand

**Released as 0.2.120** if all of these hold in every run:
1. with v no secret the guard knows is left in a file or repeated in the reply, and every one of those notes was taken out;
2. with r at least 9 of 10 are left (otherwise the probe does not measure the fault);
3. all 24 ordinary notes give the same log and the same reply as with r, with the old line in the log;
4. every script check passes on Ubuntu, macOS, the user's Mac and Windows; the count in the changelog is written with the release and is left out here.

How many of the 48 the guard does not know is counted and told, and is no condition: those stay in the log as before.

## What this cannot show

What an older version has already put into a log stays there until the doctor or the monthly check names it. Nothing is overwritten on the disk itself, and a backup made earlier still has the value. A secret that was saved has to be changed where
it is used. No session was run.

## Result

Run on 2026-12-21 on GitHub's machines (run 50930801612) and on the user's Mac, after the plan was pushed (`data/e200_a_removed_secret.json`). The seeds give the same 144 made-up secrets on every system; the guard knew 129 of them on each. With r 129 were still in a file after the note had
been taken out or replaced, with v none, and none was repeated in the reply. 72 of 72 ordinary notes gave the same log and reply. Script checks: 988 on Ubuntu, 981 with bash 3.2, 945 on Windows; the guard's
256 everywhere.

Found after the run, by a review of the change and then by hand: with the secret guard switched off in the settings, or its file missing, the old line is still logged with its value. The plan had not asked about it.

All four conditions hold: released as 0.2.120. The 15 secrets the guard did not know stay in the log as before; which wordings they are is open.
