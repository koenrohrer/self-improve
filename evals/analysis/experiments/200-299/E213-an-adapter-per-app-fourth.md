# Experiment 213: one core, an adapter per app, fourth attempt

Written and committed, with the variant patch and the probe, before the counted run. Item 17 of `dev/IMPROVEMENTS.md`.

## Why again

Experiment 210 failed because of a fault in v, on a Mac. Experiment 211 ran with that repaired and was not released, because one seed of its probe held too few starts that get notes. Experiment 212 ran with a better probe: conditions 1 and 2 held in all 12 runs, with all 780 commands the same. It is not released either, because condition 3 does
not hold: on GitHub's Windows machine one of 991 script checks failed. "A 500 KB prompt gets its line quickly" has to stay under 3 s and took 3.0, beside the other sections and again when it was run alone.

Measured since, on eight idle Windows machines of GitHub, 12 calls each of r and v by turns: the middle value is 1.2 to 2.2 s, the same for r and v on every machine to within 0.02 s, and one single call of r, the released version, took 3.2 s. On the user's Mac it is 0.25 s for both. So the check fails now and then for the released version too, and says
nothing about v. **The limit of this one check becomes 4 s on Windows**, where the hook itself is given 5; elsewhere it stays. That a long paste takes this long on Windows is a fault of its own, older than v, and is now on the work list (`dev/IMPROVEMENTS.md`, item 40).

v is the same as in 211 and 212, and so is the probe.

## Question

The part that gives the saved notes to Codex and Copilot had both apps mixed into its code. Can what is particular to an app go into a file of its own, so that a new app needs one small file and nothing else, while everything the two apps get stays
the same?

## Arms

- **r:** 0.2.125. **v:** `E213-variant.patch`: `hooks/lib/agents.sh` keeps what holds for every app (the switch, the choice of notes, the secret check, the size); `hooks/lib/apps/codex.sh` and `copilot.sh` hold the app's name, folder, hooks file, the
  starts that get the notes, the form of the answer and what is left for the user to do. The names of the apps are read from that folder.

## The yardstick

Item 17 says that saving, loading and the guard know no app's name. The plugin lives in Claude Code: its folder (`~/.claude`), the names of Claude Code's tools in the guard, its transcripts and the words "found by Claude" stay in the core. What is
counted is every *other* app. The item says so from now on.

## Seen before the plan

Experiments 210, 211 and 212, and the measurement named above.

## Counting

`E213-probe.py`: 12 made-up homes per seed with five fixed and then 60 random commands each, half of them about the other apps: switching on and off, the status, wrong names, some of them in capitals, starts of every kind, somebody else's hooks in the app's file, Codex settings that matter, the
secret guard switched off; saving, removing, undo, session starts, requests and the page in between. Both arms in the same folders, compared after every command as in 209; the first line of the starter script is new and left out. Then the time of
eleven commands. SEED 2191, 2192 and 2193 on GitHub's Windows Server 2025 (where the switch refuses), Ubuntu 26.04 and macOS 15 and on the user's Mac: 12 runs.

## What follows, fixed beforehand

**Released as 0.2.126** if all of these hold in every run:
1. every command gives the same exit status, output and files with r and v, and outside Windows at least 20 starts per seed got notes;
2. the eleven commands together take at most 1 ms each longer on average, and none more than 5 ms (on Windows 3 and 10 ms);
3. the script checks pass on Ubuntu, macOS, the user's Mac and Windows. Four are new: a name in capitals is refused in two languages; the core names no other app and no adapter has 150 lines; a made-up fourth app works with one file added; a wrong name is refused with the names there are. The
   count in the changelog is written with the release and is left out here.

## What this cannot show

Codex and Copilot were not run.

## Result

Run on 2026-12-22 on GitHub's machines (run 51073588795) and on the user's Mac, after the plan was pushed (`data/e213_an_adapter_per_app_fourth.json`). All 780 commands per seed gave the same exit status, output and files with r and v on every system; outside Windows 63 to 79 starts per seed got notes. The eleven timed commands took -0.1 to 0.2 ms
more on average, on Windows -0.1 to 0.7. The adapters have at most 14 lines. Script checks: 1040 on Ubuntu, 1032 with bash 3.2, 991 on Windows; the guard's 283 everywhere.

All three conditions hold: released as 0.2.126.
