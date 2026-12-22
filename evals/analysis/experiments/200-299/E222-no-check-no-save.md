# Experiment 222: nothing is saved while the secret guard gives no answer

Written and committed, with the variant patch and the probe, before the counted run. Item 41 of `dev/IMPROVEMENTS.md`.

## Question

Every note is shown to the secret guard before it is saved. When the guard ends with an error or its file is missing, the save goes on as if the guard had found nothing, and the reply says "Saved". Can the answer be: no check, no save, with everything else as it was?

## Arms

- **r:** 0.2.131. **v:** `E222-variant.patch`: the note command saves nothing when the guard did not answer, and says so; unless the user has switched the guard off. What is only shown (messages from old sessions, commands that failed and then worked, the page's own entries, the look-up of told lines) is left out when it could not be checked, like a secret. Taking a line out
  still works. An empty field is no longer given to the guard.

## Seen before the plan

Found by the session that builds the Windows part. Trials of this probe with SEED 4 and 5 on the user's Mac: r saved 40 of 40, v none, all 240 other commands the same, a save about 10 ms faster.

## Counting

`E222-probe.py`, per seed: 20 made-up homes per arm, five ways in which the guard is broken (killed, an error, not a script, a command missing, the file missing) times four shapes of secret; in each a save, a replacement, a look back at an old session that holds a password, and a removal. Then six homes with 40 commands each and a working
guard, in the settings ask, auto and guard off: saves of one or three facts, secrets, replacements, removals, undo, history, the page, the look back. Every tenth command is of a fixed kind, so each seed has enough of each. Then the time of a save, 15 of each arm by turns. SEED 2201, 2202 and 2203 on GitHub's
Windows Server 2025, Ubuntu 26.04 and macOS 15 and on the user's Mac: 12 runs.

## What follows, fixed beforehand

**Released as 0.2.132** if all of these hold in every run:
1. with a broken guard v saves 0 of 40, says 40 times that it was not saved, leaves no secret in any file, loses no old line, shows no password from an old session, and still takes out the line in 20 of 20;
2. r saves all 40 and shows the password in 20 of 20: otherwise the probe does not reach the fault;
3. with a working guard all 240 commands give the same exit status, output and files with r and v;
4. a save takes no longer with v than with r plus 5 ms (on Windows 15);
5. the script checks pass on Ubuntu, macOS, the user's Mac and Windows; the count in the changelog is written with the release and is left out here.

## What this cannot show

How often the guard gives no answer in daily use is not known; the doctor finds a broken one. A guard that runs and wrongly says "clean" is not part of this.

## Result

Run on 2026-12-22 on GitHub's machines (run 51115639986) and on the user's Mac, after the plan was pushed (`data/e222_no_check_no_save.json`), side by side with six others. With a broken guard r saved 40 of 40 secrets unchecked in every run and v none; with a working one all 240 commands gave the same. Every condition holds. **Not released all the same:** the variant stood on experiment 221, which failed, and the commit with the plans says that what stands on a failed one is not released from that run. It is counted again on a base without 221, as experiment 229.
