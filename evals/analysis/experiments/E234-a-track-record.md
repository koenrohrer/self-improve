# Experiment 234: a track record per note

Written and committed, with the variant patch and the probe, before the counted run. Item 3 of `dev/IMPROVEMENTS.md`.

## Question

A note has a date and a source. Nobody can see whether it was ever needed. Can every note show how often it came up for a request, was corrected and was re-checked, with counts equal to those of a replayed script of 200 events, without one more word in a session and without a slower request?

## Arms

- **r:** 0.2.131.
- **v:** `E234-variant.patch` (`plugin.patch`): the new part `hooks/lib/track.sh`, the commands `si.sh track` and `si.sh checked`, a line each in the skills notes-show and notes-cleanup that use them, and calls where a note is removed, taken back or replaced and at the end of a turn.

How v counts: the prompt hook adds one line to a small file, the day and the topics the request is about (they are named, or two of their telling words are used: the test that already decides which waiting notes are read). It starts no program for that. The counting itself is done at the end of the turn, in a hook nobody waits for, or
when a note changes. The start of a session writes one line, so that the end of its first turn counts in any case. A record hangs on the note's own words. So it goes along when a file is renamed or a topic moves out of the session, a corrected note takes its record over, and an undo gives it back. It goes when the note is in no file and in none of the last 100 changes.

## Seen before the plan

- `dev/test_track.py` (replays with seeds 1 to 4, 11 and 12, and single cases) was written together with the script. One seed found a fault: a file renamed by hand before the counts were written down lost them. Now they are written down at the end of each turn.
- The probe has a model of its own, written later. It differed from the plugin in 5 of 40 replays (seeds 100 to 139) and, once corrected, in 2 of 60 (100 to 159), and each time the model was wrong, not the plugin: a sentence that stands in two topics keeps its record when one of the two is corrected; one request that names both topics counts once; a move to a topic that holds the sentence already writes nothing, so the numbers of the changes ran apart.
  Every answer of the plugin that the model did not foresee is counted now and has to be 0. **After that, 300 replays with seeds not used before (200 to 259, 300 to 359, 400 to 459, 500 to 559, and 600 to 659 on the base this patch is made for): no count differed and no answer was unforeseen in any of them.** Looking for the cause also showed a wrong message of `si.sh checked` (a sentence given twice was called missing the second time), which is repaired.
- A save took twice as long at first (on the user's Mac 111 ms instead of 56): it counted although nothing had come up, and worked out the telling words of the changed file, all while other sessions wait for the lock. It showed when a check with six sessions writing at once lost one of 60 notes on a slow Mac of GitHub's: a session had waited its six seconds and said "Not saved".
  Now nothing is started when nothing came up, and the words are worked out at the end of the turn, in a hook nobody waits for: 50.7 ms instead of 50.2.
- The start of a session counted as well, and the user waits for that: on Windows it took 171 to 206 ms longer (270 to 356 ms before). Now the end of the first turn does it, and it takes 40 to 58 ms longer there, for reading the telling words of the notes.
- A limit of 5 ms for a save (10 on Windows) was tried and dropped before the counted run: on GitHub's Macs, where a save takes about 550 ms, three runs gave +35.5, -4.8 and +17.3, while Ubuntu gave +0.5 to +0.8 and Windows -4.8 to +5.1. `dev/test_track.py` checks the cause instead: a save touches neither the record nor the telling words when nothing came up. The time is reported.
- How often each kind of event comes was left to chance at first, and in one of 60 replays no topic had left the session. Now the numbers are fixed and only the order is random; the lower limits below follow from that.
- After a warning from another experiment about the usual language setting of a Mac, the probe and the checks run there with `LANG=en_US.UTF-8`, and a part of the made-up notes has letters outside ASCII.
- Time, on the base before 0.2.125. On Windows an ordinary request was over 5 ms at first (+6.2, +5.3, +2.4, +7.3). The time went into comparing the request with every topic and looking at each topic's file. Now topics are compared only when a word of the request is in the list at all, and a file is looked at last. After that, on three Windows machines, twice 100 rounds each:
  difference of the medians +3.6, +4.2, +5.5, +6.3, +2.1, +4.2; median of the differences in pairs +3.5, +2.9, +4.3, +3.7, +3.6, +3.7. The old version against a copy of itself gave -4.2 to +0.9 by the first way and -0.1 to +0.4 by the second. So the second way counts here. That was decided after both had been seen.
- Time, the probe as it is now but for its number of rounds, best of three calls, median of the differences in pairs. With 40 rounds (seeds 61 to 66) two of six runs on GitHub's Macs missed the limits of condition 4 (r against its own copy -2.3; v +6.8), so there are 90 rounds outside Windows now.
  With that, on the base this patch is made for (`side/base-133`, seeds 81, 82, 83), all four conditions held in 9 of 9 runs: v - r on Windows +7.1, +3.6, +6.1, on Ubuntu +1.4, +1.8, +1.1, on macOS 15 +1.1, +2.8, +3.2; r against its own copy -1.0 to +0.9. A run took at most 6 min 47 s. The limits, 5 ms and 10 on Windows, were set before these runs.

The limit for the time holds for the median of the three seeds of a system, not for each run: in experiments 226 and 227 one slow minute on a shared machine had decided. Set before this run.

## Counting

`E234-probe.py <plugin of r> <plugin of v>` with SEED, from the top of the repo:

1. **replay:** 200 random events go to r and v, each in a home of its own, and to a model that knows only what the events mean: requests about one or two topics, requests that must not count (no topic, the plugin itself, a paused session), new, replaced, removed and moved notes, undo, re-checks, files renamed by hand, another budget (so that topics move out of the session and back), new days and new sessions.
   How often each kind comes is fixed, the order is random. Every 20 events, right after a request about a topic with notes, each count of each note is compared.
2. **text:** what r and v printed for the same event, their exit status and error text. Then 200 messages somebody else wrote (`evals/analysis/data/heldout.json`) in a home with 20 topics.
3. **removed secrets:** five made-up passwords that somebody wrote into a note by hand. After the note is removed with the command, no file of the record may hold them.
4. **time:** an ordinary request, 90 rounds (on Windows 40), r, v and a second copy of r taking turns, each time the best of three calls. Counted is the median of the differences v - r in pairs. Five other kinds of request, 10 rounds each, are reported. Then three calls that do more in v: a note is saved (12 rounds), a session starts, a turn ends (10 rounds each), each beside r against its own copy.

Both arms get the same date on every file. SEED 5101, 5102 and 5103, not used before, on GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15 and on the user's Mac: 12 runs. `judge.md` names the key for each condition.

## What follows, fixed beforehand

The owner has asked for several changes in one version. So this one comes out together with the others of the same run (experiments 235, 236, 237) and with what is tested on top of them before the release. Each is stacked on the one before: if one does not hold, it and those behind it are left out and tested again.

**Released in 0.2.132** if all of these hold in every run:
1. every count is the model's and every answer the one it foresaw, over at least 40 notes compared;
2. r and v print the same for every event and every message, with the same exit status, and v prints no error text;
3. none of the removed secrets is left in the record;
4. on each system the median of the three seeds' differences, v less r, for the ordinary request is at most 5 ms, on Windows, where a program start alone varies by more, 10 ms, as in experiment 209; and r against its own copy is off by at most 2 ms in the same median, or the time counts as not measured and the condition does not hold;
5. every script check passes on Ubuntu, macOS, the user's Mac and Windows, `dev/test_track.py` with them; the count in the changelog is written with the release and is left out here.

Reported and not decisive: the time of the other five kinds of request, of a save, of the start of a session and of the end of a turn.

## What this cannot show

On Windows without Git Bash nothing is counted; `checked` says there what is left to do by hand.

- Whether "came up" is what a person would call needed. It says that a request was about the note's topic, not that the note was applied.
- Whether Claude uses the command when somebody asks which notes they use. No session was run.
- What the count is worth to a user. It is also what item 4 needs to tell a note nobody asked about.
- Codex, Copilot, and Windows without Git Bash: nothing is counted there.

## Result

Run on GitHub's machines (run 51133532292) and on the user's Mac, after the plan was pushed (`data/e234_a_track_record.json`). All 1,624 counts and every answer were those of a separate model. 200 messages somebody else wrote got the same answer from r and v, and none of five removed secrets stayed in the record. An ordinary request took 0.5 to 4.8 ms longer, on Windows 3.6 to 6.5. Script checks: 1115 on Ubuntu, 1107 with bash 3.2, 1052 on Windows; the guard's 298 everywhere.

Every condition holds: released in 0.2.132. Together with experiments 235, 236, 239, 240, 241, 242, 243, 244, 245, which were tested side by side with it: the owner has asked for several changes in one version.
