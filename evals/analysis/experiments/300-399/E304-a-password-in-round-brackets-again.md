# Experiment 304: a password in round brackets is caught, second attempt

**The count.** r: `0f8c3267`. v: `8abb9c68`. Seeds 8331, 8332 and 8333, which nobody has used. Counted once, in one run with 295, 296, 297, 299, 300, 304, 305 and 307; `dev/drafts/next-version/README.md` says who is compared with whom, and why. `E304-variant.patch` has the files this change is in. Neighbours in the same run change some of these files too, so it holds parts of theirs; the whole difference between 0.2.136 and the join is `dev/drafts/next-version/join.patch`. The probes and the judge are in `E304-set/`.

Written on 2026-12-25, before its trial. Nothing here is counted.

**Why again.** Experiment 290 was counted once, in run 51752999907, and is a NO: it stopped the values, but on one slow Mac (seed 8291) it refused a build log of 130 KB with "token" on every twentieth line as too long to be checked, in at least one of seven tries (condition 8). The slowest took 6.39 s, and the check gives up after 7. So its change stayed out of 0.2.136.

**What is different now.**
- `unwrap_round` first leaves out every line but those with the name of a secret and the one behind each: no other bracket can count. Compared on 24,000 made-up texts of brackets, names and breaks: nothing is missed, and two texts with a bracket that never closes are read more strictly.
- The loop over the lines in `find_secret` no longer sets and unsets an option of bash for each line.
- In Claude Code the check has 15 seconds instead of 7 (experiment 305).

**What that gave,** on Linux, processor time against the version without brackets: the log without the name of a secret 1.4 times (1.6 before), the one with "token" 1.84 and 1.88 times (2.0 before). The second is mostly the rules themselves, which have to read each value that stands behind a name. A shortcut that skipped values whose name stands before an earlier ":" was tried and taken back: it let 11 of 552 made-up passwords through, such as "pwd is (...)" behind another ":".

**So it depends on 305.** Without the longer limit a slow Mac may refuse such a log again. If 305 does not hold, condition 8 is judged on the join with 7 seconds.

**Arms.** r: the released 0.2.136. v: the join without experiment 295, `8abb9c68`. In the first trial v was the join with 295, so what 295 changes was judged along; changed since, before the count (table in `dev/drafts/next-version/README.md`). What 295 costs on top is judged in its own plan.

**Conditions:** 1 to 9 of `E304-set/plan-of-290.md`, unchanged, judged by `judge.py`; in 8 and 9 "0.2.135" is now r. The wordings of the count were seen in the first count. No rule was changed because of them.

**Not covered:** condition 5 times the end of a turn in Git Bash only. In PowerShell it takes 141 to 185 ms longer, in the background; `dev/drafts/next-version/README.md` has the measurement. Found after the fourth trial. The condition stays as it is, and the delay is told with the result.

**After the fifth trial,** in which one of three Macs missed condition 5 (30 KB of notes: 13.2 ms longer than 105.8, the limit is a tenth), the check asks once instead of three times for the words that name a secret. The limit stays.

**Seeds.** Trials 51 to 53; the count 8331, 8332 and 8333, which nobody has used.
