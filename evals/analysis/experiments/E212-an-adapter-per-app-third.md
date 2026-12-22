# Experiment 212: one core, an adapter per app, third attempt

Written and committed, with the variant patch and the probe, before the counted run. Item 17 of `dev/IMPROVEMENTS.md`.

## Why again

Experiment 210 failed because of a fault in v, on a Mac: a name in capitals was accepted. Experiment 211 ran with that repaired. In all 12 of its runs every one of the 720 commands gave the same answer and left the same files, and the time held. It is still not released: the first condition also asks for at least 20 starts per
seed that get notes, and SEED 2116 had 17, in both arms, because its random commands held too few. That is a fault of the probe, not of v; but the condition was fixed beforehand and is not changed after the fact.

v is the same as in 211. The probe is changed in one place: each made-up home begins with five fixed commands, a note and then the switch and one start for each of the two apps. The random commands come after them.

## Question

The part that gives the saved notes to Codex and Copilot had both apps mixed into its code. Can what is particular to an app go into a file of its own, so that a new app needs one small file and nothing else, while everything the two apps get stays
the same?

## Arms

- **r:** 0.2.125. **v:** `E212-variant.patch`: `hooks/lib/agents.sh` keeps what holds for every app (the switch, the choice of notes, the secret check, the size); `hooks/lib/apps/codex.sh` and `copilot.sh` hold the app's name, folder, hooks file, the
  starts that get the notes, the form of the answer and what is left for the user to do. The names of the apps are read from that folder.

## The yardstick

Item 17 says that saving, loading and the guard know no app's name. The plugin lives in Claude Code: its folder (`~/.claude`), the names of Claude Code's tools in the guard, its transcripts and the words "found by Claude" stay in the core. What is
counted is every *other* app. The item says so from now on.

## Seen before the plan

Experiments 210 and 211. The new probe was tried with SEED 7, 8 and 9 on the user's Mac with r in both arms: 780 of 780 the same, and 60, 73 and 71 starts with notes. It has not been run with v.

## Counting

`E212-probe.py`: 12 made-up homes per seed with five fixed and then 60 random commands each, half of them about the other apps: switching on and off, the status, wrong names, some of them in capitals, starts of every kind, somebody else's hooks in the app's file, Codex settings that matter, the
secret guard switched off; saving, removing, undo, session starts, requests and the page in between. Both arms in the same folders, compared after every command as in 209; the first line of the starter script is new and left out. Then the time of
eleven commands. SEED 2117, 2118 and 2119 on GitHub's Windows Server 2025 (where the switch refuses), Ubuntu 26.04 and macOS 15 and on the user's Mac: 12 runs.

## What follows, fixed beforehand

**Released as 0.2.126** if all of these hold in every run:
1. every command gives the same exit status, output and files with r and v, and outside Windows at least 20 starts per seed got notes;
2. the eleven commands together take at most 1 ms each longer on average, and none more than 5 ms (on Windows 3 and 10 ms);
3. the script checks pass on Ubuntu, macOS, the user's Mac and Windows. Four are new: a name in capitals is refused in two languages; the core names no other app and no adapter has 150 lines; a made-up fourth app works with one file added; a wrong name is refused with the names there are. The
   count in the changelog is written with the release and is left out here.

## What this cannot show

Codex and Copilot were not run.

## Result

Run on 2026-12-21 on GitHub's machines (run 50972955136) and on the user's Mac, after the plan was pushed (`data/e212_an_adapter_per_app_third.json`). **Not released: condition 3 does not hold.** On GitHub's Windows machine 990 of 991 script checks passed; "a 500 KB prompt gets its line quickly" took 3.0 s and has to stay under 3.
Conditions 1 and 2 hold in all 12 runs: all 780 commands gave the same answer and left the same files.

It failed beside the other sections and again when it was run alone. Measured afterwards on eight idle Windows machines, 12 calls each: middle values of 1.2 to 2.2 s, the same for r and v, and one call of r took 3.2 s. So the released version misses the limit now and then as well. Experiment 213 is the same variant and probe,
with a limit of 4 s for this check on Windows, where the hook has 5.
