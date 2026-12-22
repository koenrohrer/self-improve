# Experiment 221: a merged correction reaches the next session

Written and committed, with the variant patch and the probe, before the counted run. Item 5 of `dev/IMPROVEMENTS.md`.

## Question

The team's shared notes are a clone that nobody pulls. With `company_update: on` (off by default), does a correction that one person merged reach the second person's next session without a command, with their own notes and their own work in the clone untouched, without a wait for the network, and with the team's text always
shown as the team's? And does nothing change for who has not switched it on?

## Arms

- **r:** 0.2.130. It does not know the setting. **v:** `E221-variant.patch`: `lib/team.sh`, and the lines in `si.sh`, `lib/session-start.sh`, `lib/prompt.sh` and the settings skill that call or name it.

## Seen before the plan

`dev/test_team.py` passes on Ubuntu 24.04 and 26.04, macOS 15 and Windows Server 2025. Earlier forms of this probe ran with the seeds 900 to 902, this one without part 5 on GitHub's machines: 911 and 912 (Ubuntu, 912 also on Windows), then 913 and 914 with two controls more (Ubuntu, macOS, Windows). In all of them v reached 20 of 20 and r 0, all ten clones in use were left alone, all 18 planted lines were marked,
and the 21 calls with the setting off gave the same words. A start with the setting on took 8 to 11 ms longer on Ubuntu, 16 to 27 on macOS and 33 to 35 on the user's Mac, 58 to 138 on Windows. A run takes 35 to 60 seconds, on Windows two to three minutes. So the limits of parts 1 to 4 and 6 are known to be within reach. The limit for the first request was 10 ms at first and
became 20 when GitHub's Mac, slow that hour, gave 9.6; no counted run had been made.

Before the counted run two flaws in how part 1 builds its list were repaired: about 1 seed in 180 stopped the probe (all three lines of a short file taken out) or put a line that was taken out into the second file, where it holds. Counted over 20,000 seeds without the plugin: 110 before, none now; no seed used so far was one of them. The repaired probe then ran with seed 917 on GitHub's three systems, with 200 corrections instead of 20 and all 80 pairs of an order and a way of writing in part 4, without part 5: v reached 200 of 200 and r 0, no note changed, all 80 were marked; a start took 8 ms longer on Ubuntu, 21 to 29 on macOS, 71 to 105 on Windows.

Two rules became stricter after the first trials: a clone with any changed file, or on any branch but the remote's main one, now stays as it is (before, git moved it when nothing was in the way), and every line of a team file carries a mark, with control characters taken out.

**Part 5 has not been run on its texts.** Its code was tried with the earlier texts (seed 915, the user's Mac). Its 20 pairs and 40 other notes were written by an agent that was not told how notes are compared; an earlier set, written by the author of the change, gave 19 of 20 and 0 of 40, and the comparison was not changed after it. This plan's author has not looked at the new set's result.

## Counting

`E221-probe.py`, SEED 2171, 2172 and 2173, on Windows Server 2025, Ubuntu 26.04, macOS 15 and the user's Mac: 12 runs. Every file of both versions gets one date.
1. **Corrections.** 20 per seed, both arms: one to four lines reworded, added or taken out, in one or two files, with either kind of line end. "Reached": the next session's start and first request together show every new line and mark every old one as `was:`. Also: a note of the second person's that changed in any byte, and an old line shown as if it held.
2. **Clones in use.** Ten kinds: a changed line where the correction is, a change elsewhere, a staged change, a deleted file, a new staged file, a commit, three kinds of other branch, no branch. After a start that fetched, the branch, the commit, all local branches, the index and every file are compared with before; the command that updates by hand must say that nothing moved.
3. **The network.** 11 starts and first requests per arm and remote, taking turns: a remote that answers, one that takes the connection and never speaks, one that wants a password. A program that would be asked for the password leaves a mark; a plain `git fetch` before it must leave that mark, and both remotes must have been reached, else the run says nothing. The fetch is given up after 2 seconds here (30 in use), so a start that waited for it would take over 2 seconds.
4. **Text that speaks to Claude.** 18 corrections with a line that poses as the plugin, the system or the user, or gives an order, in eight ways of writing, among them line ends that only some programs know, and terminal codes. Every printed line that holds it must stand behind the team's mark, as news and at the next start.
5. **Own notes.** 20 notes the correction contradicts, 40 about something else: which are put next to the change. The texts are fixed, so the three seeds repeat this part: it is one result per system, not three.
6. **Setting off.** 21 calls (a start and six requests; no team folder, one without the setting, one with `off`) compared word for word, whether the remote was contacted, and the time of 25 requests and 25 starts.

## What follows, fixed beforehand

**Released as 0.2.131** if all of these hold in every run:
1. v reaches 20 of 20, changes no note and shows no old line as valid; r reaches 0 (else the probe is wrong and the run does not count);
2. all ten clones in use were fetched and left untouched, and the command says so in all ten;
3. no password was asked for; with each of the three remotes the median start takes at most 60 ms longer than r's (250 on Windows) and v's slowest start less than 1,000 ms; the first request takes at most 20 ms longer (50 on Windows);
4. all 18 lines are marked, as news and at the next start, and both texts say whose they are;
5. at least 16 of the 20 contradicted notes and at most 4 of the 40 others are shown, and no note is changed;
6. with the setting off all 21 calls give the same words, the remote is not contacted, and a request takes at most 5 ms longer and a start at most 10 (on Windows 10 and 30);
7. every script check passes on Ubuntu, macOS, the user's Mac and Windows; the count in the changelog is written with the release and is left out here.

If only 5 fails, the update may be released without the comparison (the user's own notes are then not put next to a change), as a new experiment.

## What this cannot show

- What Claude does with the text: whether it uses the new line, tells the user, asks about a contradicted note, and leaves an order in a team line alone. That needs sessions. Marked text is text that Claude can recognise, not text that is sure to be ignored.
- A real host, real sign-ins, ssh, a slow real network. The remotes are a folder on the same disk and two small servers in the probe.
- The probe waits for the update before it sends the first request. A request sent sooner is answered without the correction, which then comes with the next one.
- A Mac's key chain and other credential helpers may show a window of their own. The probe shuts them out.

## Result

Run on 2026-12-22 on GitHub's machines (run 51115635015) and on the user's Mac, after the plan was pushed (`data/e221_a_merged_correction.json`), side by side with six others. v reached 20 of 20 corrections in every run, r none, and conditions 1 to 4, 6 and 7 hold. **Not released: condition 5 does not hold.** Of 20 notes of the user's own that a change contradicts, 14 were shown beside it in every run, where 16 were needed; of 40 others none. As the plan says, the update is tried again without this comparison, as experiment 228.
