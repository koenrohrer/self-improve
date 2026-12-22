# Experiment 210: one core, an adapter per app

Written and committed, with the variant patch and the probe, before the counted run. Item 17 of `dev/IMPROVEMENTS.md`.

## Question

The part that gives the saved notes to Codex and Copilot had both apps mixed into its code. Can what is particular to an app go into a file of its own, so that a new app needs one small file and nothing else, while everything the two apps get stays
the same?

## Arms

- **r:** 0.2.125. **v:** `E210-variant.patch`: `hooks/lib/agents.sh` keeps what holds for every app (the switch, the choice of notes, the secret check, the size); `hooks/lib/apps/codex.sh` and `copilot.sh` hold the app's name, folder, hooks file, the
  starts that get the notes, the form of the answer and what is left for the user to do. The names of the apps are read from that folder.

## The yardstick

Item 17 says that saving, loading and the guard know no app's name. The plugin lives in Claude Code: its folder (`~/.claude`), the names of Claude Code's tools in the guard, its transcripts and the words "found by Claude" stay in the core. What is
counted is every *other* app. The item says so from now on.

## Seen before the plan

One trial with SEED 7 on the user's Mac: 180 commands the same, nothing slower. The checks with a made-up fourth app passed.

## Counting

`E210-probe.py`: 12 made-up homes per seed with 60 random commands each, half of them about the other apps: switching on and off, the status, wrong names, starts of every kind, somebody else's hooks in the app's file, Codex settings that matter, the
secret guard switched off; saving, removing, undo, session starts, requests and the page in between. Both arms in the same folders, compared after every command as in 209; the first line of the starter script is new and left out. Then the time of
eleven commands. SEED 2101, 2102 and 2103 on GitHub's Windows Server 2025 (where the switch refuses), Ubuntu 26.04 and macOS 15 and on the user's Mac: 12 runs.

## What follows, fixed beforehand

**Released as 0.2.126** if all of these hold in every run:
1. every command gives the same exit status, output and files with r and v, and outside Windows at least 20 starts per seed got notes;
2. the eleven commands together take at most 1 ms each longer on average, and none more than 5 ms (on Windows 3 and 10 ms);
3. the script checks pass on Ubuntu, macOS, the user's Mac and Windows. Three are new: the core names no other app and no adapter has 150 lines; a made-up fourth app works with one file added; a wrong name is refused with the names there are. The
   count in the changelog is written with the release and is left out here.

## What this cannot show

Codex and Copilot were not run.

## Result

Run on 2026-12-21 on GitHub's machines (run 50962170549) and on the user's Mac, after the plan was pushed (`data/e210_an_adapter_per_app.json`). **Not released: condition 1 does not hold.** On GitHub's macOS 710, 716 and 711 of 720 commands gave the same answer, and the files were the same after 664, 700 and 667.
In the other nine runs everything was the same after all 720, and condition 2 holds in all 12.

Looked into afterwards: the fault is in v. `agents on Codex`, with a capital, was refused by r and accepted by v, which then wrote the setting `Codex_notes`, that nothing reads. The name was tested with the pattern `[!a-z]`; bash 3.2 counts capitals into `a-z` in the language of an ordinary terminal, and the disk
of a Mac finds `codex.sh` under `Codex.sh`. On the user's Mac no language was set in the counted run, so it did not show there. The released version has the names written out and does not have the fault. Experiment 211 is the second attempt, with the exact names, and with a language set in the probe and in the script checks.
