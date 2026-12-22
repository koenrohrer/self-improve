# Experiment 208: the helper script in parts

Written and committed, with the variant patch and the probe, before the counted run. Item 16 of `dev/IMPROVEMENTS.md`.

## Question

`si.sh` is one file of 2,744 lines, and bash reads all of it for every hook. Can it be cut into parts of one job each, none longer than 600 lines, so that every command does exactly what it did and none gets slower?

## Arms

- **r:** 0.2.124. **v:** `E208-variant.patch`: `si.sh` keeps what several commands share and the list of commands; fifteen parts lie in `hooks/lib/`, and a table in `si.sh` says which parts a command loads. The lines were moved by a script, not
  rewritten: every line of the old file is in the new ones. New are only the loader, its table and a first line in each part. If a part is missing, the hook's own fallback speaks, as it does when the script is missing.

## Seen before the plan

Trials on the user's Mac with other seeds than the counted ones: 480 random commands gave the same output, exit status and files, and each of nine commands took 3 to 5 ms less. Three mistakes in the table of parts were found by following every call
from every command, before any trial; that is now a script check. The probe also found the fault repaired in 0.2.123.

## Counting

`E208-probe.py`: 12 made-up homes per seed with 60 random commands each (24 kinds: every hook, saving, replacing, removing, undo, the page, the switches, the look-back, the other apps, a wrong command), both arms one after the other in the same
folders and with the same steps of time. Compared after every command: exit status, output, error text and every file in the home, but for the real clock and the page's random number. Then the time of nine commands, 15 times each, the arms taking
turns. SEED 2081, 2082 and 2083 on GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15 and on the user's Mac: 12 runs.

## What follows, fixed beforehand

**Released as 0.2.125** if all of these hold in every run:
1. every command gives the same exit status, output and files with r and v, and none prints an error text that r does not print;
2. the nine commands together take no longer than with r, and none takes more than 5 ms longer (on Windows, where a program start alone varies by more, 10 ms);
3. no file is longer than 600 lines, and every script check passes on Ubuntu, macOS, the user's Mac and Windows; the count in the changelog is written with the release and is left out here.

## What this cannot show

Time was measured on idle machines with small homes. A command that no random step reached is covered by the script checks only.

## Result

Run on 2026-12-21 on GitHub's machines (run 50955798833) and on the user's Mac, after the plan was pushed (`data/e208_in_parts.json`). **Not released: condition 1 does not hold.** On the user's Mac the files in the home were the same after 690, 700 and 660 of 720 commands;
the differences noted were all in the notes page. In the nine runs on GitHub's machines they were the same after all 720. Exit status, output and error text were the same everywhere, and condition 2 holds in all 12 runs: every timed command was faster with v.

Looked into afterwards: the cause is the probe, not the parts. It copied the two versions with their files' own dates, and on the user's Mac v's page template was older than the made-up pages and r's newer, so only r built them again. r against itself with that one date changed gives the same
three numbers. Experiment 209 is the declared second attempt, with the same patch and a probe that gives both versions the same dates.
