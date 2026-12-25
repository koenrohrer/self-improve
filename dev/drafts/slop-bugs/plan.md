# Experiment 319, draft plan: two gaps in the secret guard, and the other bugs that the audit found in the plugin (row 81)

It goes to `main` before the deciding run, which is judged once. The change is `variant.patch` in this folder, against `02f5c775`: the coming 0.2.138. Its plugin differs from `d9bdb275`, on which the trials ran, in the version number only.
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
