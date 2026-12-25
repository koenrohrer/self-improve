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

## Result

Counted once on 2026-12-25, together with the seven others of the next version, on commit `4b23e683` ([run](https://github.com/koenrohrer/self-improve/actions/runs/51826854304)), judged with this experiment's judge:

```
condition 1: yes, of 102 lines with a value in round brackets r stops at most 0, v at least 99, its scan names at least 99
condition 2: yes, harmless texts that v refuses: remarks 0 of 1584; that v refuses and r does not: kept texts 0 of 18639, lines of this repo 0 of 21015
condition 3: yes, of the 40 planted v finds at least 40, with round brackets at least 40
condition 4: yes, 360 values taken out of a note, from the end of that turn on in no copy but those the scan names
condition 5: yes, v less r, at most: a note 0.05 ms, a note with a remark 0.07 ms, 30 KB of notes -6.66 ms, 30 KB of code with brackets 12.07 ms, nothing changed 27.5 ms, a note changed by hand 626.8 ms
condition 8: yes, a build log of 130 KB, v at most ubuntu-26.04 bash 1.12 times, macos-15 bash 1.36 times, windows-2025 bash 0.93 times, windows-2025 powershell 1.21 times, windows-2025 pwsh 1.07 times as long as r
   windows-2025 8331 powershell, no name: r 0.87 s, v 0.86 s, slowest 3.05; r said allowed, v allowed
   windows-2025 8331 powershell, token on each 20th line: r 1.05 s, v 1.19 s, slowest 1.2; r said allowed, v allowed
   windows-2025 8331 pwsh, no name: r 0.79 s, v 0.78 s, slowest 0.92; r said allowed, v allowed
   windows-2025 8331 pwsh, token on each 20th line: r 0.89 s, v 0.96 s, slowest 0.99; r said allowed, v allowed
   windows-2025 8332 powershell, no name: r 0.95 s, v 0.92 s, slowest 3.13; r said allowed, v allowed
   windows-2025 8332 powershell, token on each 20th line: r 1.14 s, v 1.37 s, slowest 1.39; r said allowed, v allowed
   windows-2025 8332 pwsh, no name: r 0.89 s, v 0.83 s, slowest 1.0; r said allowed, v allowed
   windows-2025 8332 pwsh, token on each 20th line: r 1.05 s, v 1.06 s, slowest 1.16; r said allowed, v allowed
   windows-2025 8333 powershell, no name: r 0.72 s, v 0.72 s, slowest 5.42; r said allowed, v allowed
   windows-2025 8333 powershell, token on each 20th line: r 0.88 s, v 1.05 s, slowest 1.07; r said allowed, v allowed
   windows-2025 8333 pwsh, no name: r 0.71 s, v 0.67 s, slowest 0.83; r said allowed, v allowed
   windows-2025 8333 pwsh, token on each 20th line: r 0.78 s, v 0.84 s, slowest 0.87; r said allowed, v allowed
condition 9: yes, of 32400 texts r stops 6333 and v 8608; stopped by r and not by v: 0
condition 6, the 200 KB on a quiet Mac, and condition 7, the jobs of the checks: see the plan
1 TO 5, 8 AND 9 HOLD
```

**All conditions hold.** It comes in the version after 0.2.136, without 295 and 299, whose counts did not hold.

Of the 171 jobs of the run 170 passed. `docs` failed only over the number of checks in the changelog, which is written at the release, as the plan allows.

**Condition 6, on the owner's Mac at rest,** measured once after the run, on 2026-12-25 from 14:21 to 14:31, seed 8334, first 0.2.136 and then `ac72c5bb`, the version without 295 and 299. Its `secret-guard.sh` is the same file as in the version counted here (`8abb9c68`).

| 200 KB, 16 texts | 0.2.136 | next version | limit |
|---|---|---|---|
| slowest text | 1,485 ms | 1,164 ms | 1,500 |
| middle text | 847.5 ms | 819 ms | |
| the four made-up texts | 838 to 843 ms | 922 to 927 ms | 1,500 |
| a note, slowest of five | 13.3 ms | 12.8 ms | 15 |

So long documents got faster and the made-up texts about a tenth slower. The load of the last minute was 1.43 and 1.48 at the start, where at most 1.5 is asked, and went up to 2.56 and 2.30 while the script ran; the Mac's usual programs were open, and no other test was seen running before the start. The second part had to wait about six minutes for the load to drop. Everything the script printed is in `E304-set/timing-0.2.136.txt` and `E304-set/timing-ac72c5bb.txt`.

**The judge was called twice.** The first time `SEEDS` was set. Then this judge expects the words of the trials, found none of them in a count, and said NO to everything. The second call is the one its own help gives for a count. The logs and the limits were the same.
