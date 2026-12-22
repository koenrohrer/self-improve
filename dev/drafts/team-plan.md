# Experiment NNN (draft): a merged correction reaches the next session

Draft for item 5. To be numbered, committed and pushed with the variant patch and the probe before the counted run.

## Question

The team's shared notes are a clone that nobody pulls. With `company_update: on`, does a correction that one person merged reach the second person's next session, without a command, with their own lines untouched, and does nothing change for who has not switched it on?

## Arms

- **r:** the released version. It ignores the setting. **v:** the variant patch: `lib/team.sh`, and the lines in `si.sh`, `lib/session-start.sh` and `lib/prompt.sh` that call it.

## Seen before the plan

`dev/test_team.py` (79 checks, 20 fixed corrections) on the user's Mac and on GitHub's machines, and dry runs of this probe: seed 900 on the user's Mac (cut down), 901 and 902 on Windows, Ubuntu and macOS (`ci/team-3`). In those six, v reached 20 of 20 and r 0, no note changed, and all twelve requests were the same; a request took at most 0.4 ms longer,
a start with the setting on 11 to 25 ms longer on Ubuntu and macOS and 79 to 108 ms on Windows. So the thresholds below are known to be within reach. The 20 pairs of part 2 were written before the comparison was run on them; the first run showed 19 of the 20 contradicted notes and 0 of
the 40 others, and nothing was changed after it. They are no longer unseen: part 2 repeats a known result on other systems. New pairs, written by someone who has not read `team_news`, would be the stronger test.

## Counting

`team-probe.py`, SEED x three new ones, on Windows Server 2025, Ubuntu 26.04, macOS 15 and the user's Mac: 12 runs.
1. **Corrections.** 20 per seed: one to four lines reworded, added or taken out, in one or two files, with either kind of line end. "Reached": the next session's start and first request together show every new line and mark every old one as `was:`. Also counted: notes of the second person that changed in any byte, and old
   lines shown as if they still held.
2. **Own notes.** 20 notes the change contradicts, 40 about something else: which are put next to the change.
3. **The rest.** Twelve requests, half with the setting off, answered word for word as r does; the median time of 25 requests and 11 starts, setting off and on; with it on, the remote takes the connection and never answers.

## What follows, fixed beforehand

**Released** if in every run: v reaches 20 of 20, changes no note and shows no old line as valid; at least 18 of the 20 contradicted notes are shown and at most 4 of the 40 others; all twelve requests are the same; a request takes at most 5 ms longer than with r (median), and a start with the remote that never
answers at most 150 ms longer than r's (300 on Windows). And every script check passes on all systems. If r reaches a case, the probe is wrong and the run does not count.

## What this cannot show

- What Claude does with the text: whether it uses the new line, tells the user, and asks about a note of theirs instead of changing it. That needs sessions (experiment 180's worlds with the setting on would do).
- A real host, real sign-ins, a slow real network. The remote is a folder on the same disk; refusal, silence and a password request are played by a small server in `dev/test_team.py`.
- The probe waits for the update before it sends the first request. A request sent sooner is answered without the correction, which then comes with the next one.
