# Experiment 209: the helper script in parts, second attempt

Written and committed, with the variant patch and the probe, before the counted run. Item 16 of `dev/IMPROVEMENTS.md`.

## Question

`si.sh` is one file of 2,744 lines, and bash reads all of it for every hook. Can it be cut into parts of one job each, none longer than 600 lines, so that every command does exactly what it did and none gets slower?

## Arms

- **r:** 0.2.124. **v:** `E209-variant.patch`: `si.sh` keeps what several commands share and the list of commands; fifteen parts lie in `hooks/lib/`, and a table in `si.sh` says which parts a command loads. The lines were moved by a script, not
  rewritten: every line of the old file is in the new ones. New are only the loader, its table and a first line in each part. If a part is missing, the hook's own fallback speaks, as it does when the script is missing.

## Seen before the plan

Experiment 208 had the same patch and was not released: on the user's Mac 30, 20 and 60 of 720 comparisons found a notes page that differed. The cause was in the probe. It copied each version with its files' own dates, and a page is built again when a file of the
plugin is newer than the page. r had been unpacked minutes before, v's page template was hours old, so r built pages that v left alone. r against itself, with only the date of that one file changed, gives the same 690, 700 and 660 of 720; r against v with equal
dates gives 720 of 720 on the three seeds of 208, and so it did in six more runs on a busy machine. The probe now gives every file of both versions one date: in every other home older than all pages, in the rest newer. Nothing else was changed, and the seeds are new.

Trials on the user's Mac with other seeds than the counted ones: 480 random commands gave the same output, exit status and files, and each of nine commands took 3 to 5 ms less. Three mistakes in the table of parts were found by following every call
from every command, before any trial; that is now a script check. The probe also found the fault repaired in 0.2.123.

## Counting

`E209-probe.py`: 12 made-up homes per seed with 60 random commands each (24 kinds: every hook, saving, replacing, removing, undo, the page, the switches, the look-back, the other apps, a wrong command), both arms one after the other in the same
folders and with the same steps of time. Compared after every command: exit status, output, error text and every file in the home, but for the real clock and the page's random number. Then the time of nine commands, 15 times each, the arms taking
turns. SEED 2091, 2092 and 2093 on GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15 and on the user's Mac: 12 runs.

## What follows, fixed beforehand

**Released as 0.2.125** if all of these hold in every run:
1. every command gives the same exit status, output and files with r and v, and none prints an error text that r does not print;
2. the nine commands together take no longer than with r, and none takes more than 5 ms longer (on Windows, where a program start alone varies by more, 10 ms);
3. no file is longer than 600 lines, and every script check passes on Ubuntu, macOS, the user's Mac and Windows; the count in the changelog is written with the release and is left out here.

## What this cannot show

Time was measured on idle machines with small homes. A command that no random step reached is covered by the script checks only.

## Result

Run on 2026-12-21 on GitHub's machines (run 50959505027) and on the user's Mac, after the plan was pushed (`data/e209_in_parts_again.json`). All 720 commands per seed gave the same exit status, output and files with r and v on every system. The nine timed commands took 3.9 to 6.2 ms less on average,
on Windows 3.6 to 7.6; an ordinary request on the user's Mac 14.6 ms instead of 18.4. The longest file has 585 lines. Script checks: 1036 on Ubuntu, 1028 with bash 3.2, 991 on Windows; the guard's 283 everywhere.

All three conditions hold: released as 0.2.125.
