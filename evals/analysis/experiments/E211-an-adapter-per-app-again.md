# Experiment 211: one core, an adapter per app, second attempt

Written and committed, with the variant patch and the probe, before the counted run. Item 17 of `dev/IMPROVEMENTS.md`.

## Why again

Experiment 210 failed on GitHub's macOS in all three seeds: `agents on Codex`, with a capital, was refused by r and accepted by v, which then wrote a setting nothing reads. The name was tested with `[!a-z]`, and in the language of an ordinary terminal bash 3.2 counts
capitals into `a-z`; the disk of a Mac finds `codex.sh` under `Codex.sh`. The user's Mac did not show it, because the counted run there had no language set. v now takes only the exact names of the files, and the probe and the script checks run with a language set.

## Question

The part that gives the saved notes to Codex and Copilot had both apps mixed into its code. Can what is particular to an app go into a file of its own, so that a new app needs one small file and nothing else, while everything the two apps get stays
the same?

## Arms

- **r:** 0.2.125. **v:** `E211-variant.patch`: `hooks/lib/agents.sh` keeps what holds for every app (the switch, the choice of notes, the secret check, the size); `hooks/lib/apps/codex.sh` and `copilot.sh` hold the app's name, folder, hooks file, the
  starts that get the notes, the form of the answer and what is left for the user to do. The names of the apps are read from that folder.

## The yardstick

Item 17 says that saving, loading and the guard know no app's name. The plugin lives in Claude Code: its folder (`~/.claude`), the names of Claude Code's tools in the guard, its transcripts and the words "found by Claude" stay in the core. What is
counted is every *other* app. The item says so from now on.

## Seen before the plan

Experiment 210, with 0.2.125 as r and without this repair in v. Old against old and new against new gave no difference on GitHub's macOS with its seeds. All script checks with a language set passed on the user's Mac. One trial of this probe with SEED 7 there.

## Counting

`E211-probe.py`: 12 made-up homes per seed with 60 random commands each, half of them about the other apps: switching on and off, the status, wrong names, some of them in capitals, starts of every kind, somebody else's hooks in the app's file, Codex settings that matter, the
secret guard switched off; saving, removing, undo, session starts, requests and the page in between. Both arms in the same folders, compared after every command as in 209; the first line of the starter script is new and left out. Then the time of
eleven commands. SEED 2114, 2115 and 2116 on GitHub's Windows Server 2025 (where the switch refuses), Ubuntu 26.04 and macOS 15 and on the user's Mac: 12 runs.

## What follows, fixed beforehand

**Released as 0.2.126** if all of these hold in every run:
1. every command gives the same exit status, output and files with r and v, and outside Windows at least 20 starts per seed got notes;
2. the eleven commands together take at most 1 ms each longer on average, and none more than 5 ms (on Windows 3 and 10 ms);
3. the script checks pass on Ubuntu, macOS, the user's Mac and Windows. Four are new: a name in capitals is refused in two languages; the core names no other app and no adapter has 150 lines; a made-up fourth app works with one file added; a wrong name is refused with the names there are. The
   count in the changelog is written with the release and is left out here.

## What this cannot show

Codex and Copilot were not run.

## Result

Run on 2026-12-21 on GitHub's machines (run 50970219692) and on the user's Mac, after the plan was pushed (`data/e211_an_adapter_per_app_again.json`). **Not released: condition 1 does not hold for SEED 2116.** Its random commands held only 17 starts that get notes, in both arms and on all three systems outside Windows; the condition asks for 20.
Everything else holds: all 720 commands gave the same answer and left the same files in all 12 runs, and the time was within its limits.

The fault is in the probe, which left the number of starts to chance. Experiment 212 is the same variant with a probe in which every home has a start in each app.
