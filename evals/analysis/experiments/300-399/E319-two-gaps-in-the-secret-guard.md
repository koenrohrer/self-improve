# Experiment 319: Two gaps in the secret guard, and the other bugs that the audit found in the plugin

**Released in 0.2.138.** The plan came to `main` as `ce7ebebe`, before the count, then in `dev/drafts/slop-bugs/plan.md`. Its scripts and the patch now lie in `E319-set/`, as they were; where they name a path, it is the old one.

**The plan was on `main` as `ce7ebebe` before the deciding run, which was judged once. It passed; the result is at the end.** The change is `variant.patch` in this folder, against `02f5c775`: the coming 0.2.138. Its plugin differs from `d9bdb275`, on which the trials ran, in the version number only.
All passwords and keys here and in the probe are made up.

## What was wrong

- **The switch.** The guard took `# secret_guard: off`, a line that is commented out, for the switch that turns it off. An `off` that a later `on` takes back also counted. The plugin's own
  settings page said "on" in both cases. The guard now reads the line as every other setting is read: the last one counts, with nothing but blanks or one dash in front.
  So `OFF`, `* secret_guard: off` and `secret_guard : off` no longer switch it off either.
- **A password with a backslash and an n, r or t in it**, as typed, was cut in two at that place, and neither half looked like a password. The same password with a backslash and a q was refused. File edits
  and saved notes now get one more look at the text as it was typed. Shell commands are read as before, because there `\n` is a line end for `printf`.
- **Others**, each with a script check that fails without the repair: "ship" was found in "relationship", so a repeated request was not remembered; a repo that switches Claude Code's own memory back on was
  reported as off; `repo-on` said saving had not been off while a folder above keeps it off; the import named files at the wrong place; look back garbled a Windows path; `--speed` was wrong on a Mac; two
  options of the notes page in PowerShell; a lock in PowerShell that is a folder. A subagent is now told of the team's notes with the same caution as the session (only with `company_update: on`).
- About 60 lines that did nothing are gone.

## Seen before the plan

First trial on GitHub's machines, seeds 11 and 12 (run 51840995944): conditions 1 to 6 held in every shell, PowerShell 7 and 5.1 among them, where the change had never run before. Condition 7 failed in
one of two Macs (end of a turn 33 and 39 ms) and one of two Git Bash jobs (204 and 238 ms), and held in the others (37 and 37, 200 and 201 ms). The probe let both versions share a home folder, so the first of each
pair did work that the second was spared. Since then each has a home of its own, and the times are compared pair by pair. No limit was changed.

Second trial, seeds 13 and 14 (run 51842580088): every condition from 1 to 7 held in all six jobs. The script checks beside it (run 51842580241) found two faults:
saving a note no longer made an empty change log, which PowerShell does, and the line is back; and one new check called a script by a path that Git Bash does not take. Both passed in run 51844050880.

## The count

`probe.py` on Windows (Git Bash, PowerShell 7 and 5.1), macOS and Linux, `02f5c775` (r) against the change (v), through the hook as the app calls it. For each shell and seed: 14 settings files, 60 random
passwords with a typed pair and the same 60 with a `\q`, 240 harmless lines (Windows paths and code), 32 shell commands. Seeds 31901 to 31903, which nobody has used. The script checks run beside it, all of them, started by hand on the same commit.
The run is `run.yml` in this folder, on the branch `koen/project-thread-5a506l`.

## What follows, fixed beforehand

It is released when all of these hold for every shell and seed, and otherwise the part that failed stays out:

1. v answers all 14 settings files right; r answers the first five wrong, or the probe did not test the gap.
2. Of the passwords whose twin v refuses, v refuses at least 95 in 100, and more than r. The twins refused are at least 30.
3. Nothing that r refuses is let through by v (the settings files aside).
4. v refuses at most 2 in 100 of the harmless lines that r lets through.
5. Every shell command gets the same answer from both.
6. A small note takes at most 5 ms longer, at the median of 30 pairs, in Git Bash and PowerShell 15 ms; 200 KB of clean notes at most a tenth longer, at the median of 15 pairs.
7. The start of a session, a prompt and the end of a turn take at most 5 ms longer, at the median of 60 pairs, in Git Bash 15 ms.
8. Every script check passes on all of GitHub's machines. Only the number of checks in the changelog may be off: it is written at the release.

A job that ends by a fault of the machine, before it has measured anything, is run again; nothing else is. When condition 6 or 7 fails in one job, the other jobs of that system are not asked to outvote it.

## What it cannot show

- Whether a subagent heeds the caution: no session with a model is run. The words are those the session start already uses.
- A password written into a note by a shell command, with such a pair in it, still gets through. So does one whose pair is followed by another backslash or stands right behind "=" or ":". Both go to `docs/limits.md`.
- 200 KB of nothing but Windows paths took 1.5 s in place of 0.3 s here on Linux. The guard's own time limit still holds, and a text that runs into it is refused.

## Result, 2026-12-25: passed

Run 51846436624 on commit `ffcbc94b`, seeds 31901 to 31903, nine jobs, 15 pairs of shell and seed; its lines are in `count.txt`. The script checks: run 51846435114, started by hand on the same commit.

| Condition | Result |
|---|---|
| 1. the switch | v right in 14 of 14 settings files, in all 15; r wrong in exactly the first five |
| 2. passwords with a typed pair | v refuses 180 of 180 in every shell, r 125 of 180. All 180 twins are refused |
| 3. let through that r refuses | none |
| 4. harmless lines newly refused | 0 of 720 in every shell |
| 5. shell commands | the same answers, 24 of 96 refused |
| 6. times of the guard | a small note at most 0.7 ms longer in bash, 0.3 in Git Bash, 4.7 in PowerShell; 200 KB of clean notes at most 1.03 times |
| 7. times of the other hooks | at most 4.4 ms longer, for a prompt on one of three Macs (86 ms). The limit is 5. On the other two Macs it was 0.5 ms longer and 0.6 shorter, on Linux 0.1 longer |
| 8. script checks | 60 of 61 jobs passed. `docs` failed only over the number of checks in the changelog: it says 1540, 1539 ran |

**Read by hand, by the release thread before the run,** on a Mac with bash 3.2: 406 settings files (a real "off" is honoured, no file that kept the guard on switches it off now) and 27 harmless lines of its own, none newly refused.

**What the numbers hide**

- The passwords are made by a random rule with capitals, small letters and digits. A password that the guard does not take for one without such a pair, it does not find with one either: in trials with 1,500 looser ones on Linux 628 were
  refused before and 1,180 now, and 1,103 of their twins.
- The harmless lines are of eight kinds. In trials with 1,500 made-up Windows paths behind words such as "the password file is", 25 were refused in place of 10.
- A text full of such pairs takes much longer than before. The times are in `texts.md`, for `docs/limits.md`.

**What follows:** the change goes into 0.2.138.
