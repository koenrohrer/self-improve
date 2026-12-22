# Open before the plan of item 3 can be committed (2026-12-21, work stopped by the usage limit)

1. **Two of 60 replays still differ** (seeds 100 to 159, Ubuntu, run 50970758500, with the model corrected once more). Not explained, so it is open whether plugin or probe is wrong:
   - seed 123: 21 differences, the first at event 119: a sentence that stood in two topics has 4 re-checks in the model, 3 in the plugin. A guess, not checked: the model counts one re-check twice when both places are drawn.
   - seed 119: 2 differences, at event 199: a note saved in `warehouse` at event 177 is in the model (came up once) and is not shown by `si.sh track` at all. No guess. Look at this one first: it could be a lost note.
   To see the events: print the arguments in `both()` and the notes that differ in `probe.py`.
2. Seed 53 and four more differed before that correction: the model counted one request twice when it named both topics a sentence stands in. The plugin counts it once. `dev/test_track.py` has the same correction and **has not been run since**.
3. `plan.md` and `judge.md` hold the words TRIALS, LIMIT, WINDOWS and PYLIMIT where the trials and the time limit go. An ordinary request, median of pairs: Windows +4.7, 5.7, 6.5; +6.0, 4.3, 5.3; +4.1, 6.0, 4.0. Ubuntu +1.3 to 2.4, macOS 15 +0.6 to 3.9, the owner's Mac +2.7 twice.
   So 5 ms does not hold on Windows; experiment 209 allowed 10 there. One of six readings on macOS 15 had r against its own copy off by 2.1.
4. A 2 KB message: +18 to 33 ms on Windows, +37 to 69 on Macs with `LANG` set, +8 to 17 on Ubuntu.
5. Two functions in a part of their own (`topics.sh`) or in `rules.sh` were timed against `track.sh`: no gain, taken out again.
