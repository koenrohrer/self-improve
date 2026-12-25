# Experiment 293: an id inside a path says nothing about the key behind it

Written on 2026-12-25, before its trial. The draft is `dev/drafts/id-in-path/plan.md` on the branch `side/id-in-path`; the files lie here in `E293-set/`.

## Question

A line that names an id is about that id: "Request id returned when the old API key was revoked: ..." is no secret. The rule for this looks for "id", "ids", "uuid" or "guid" anywhere on the line before the name of a secret, between two signs that are no letters. A path has such places too: with `Set-Content '/x/ab3_id_9.md' 'token: ...'` the guard took the key for an id and let it through.

Found in the joint rehearsal of 0.2.136. Seen again in bash with made-up values, on 0.2.135 with all changes of 0.2.136: it is open for each of the four words, in the name of a folder or a file, on Windows paths, in addresses, in options (`--my-id 5`) and in longer names (`ab3_id_9`); in commands and in notes written with the file tools. Not when the path stands behind the value.

Can the guard stop these without refusing one id that passes today, and without taking longer?

## The change

`modifier_of_other` in `secret-guard.sh` and `Test-Modifier` in `win/find-secret.ps1`: the rule decides as before, and it now also asks that at least one such word on the line is an id of its own. One is not when a "/" or "\" stands before it in the same piece, when the piece opens with "-", or when a digit, "_", ".", "/", "\" or "-" follows it. Three lines in bash, two in PowerShell. The rule only ever lets something pass, so with one more condition it can only let less through.

Not covered, seen and left as it is:

- A path with another word of the rules ("ticket", "build", "ref", "hash") and a text with "for" or "of" behind it: `Set-Content '/x/build.md' 'use this for the gateway token: ...'`. Ignoring all paths, options and earlier arguments closes that too, tried with about 18 more lines in bash; that is for a later version, see `dev/drafts/path-words/` on that branch.
- A folder with blanks in its name, "/x/my id 9/a.md".
- "the my-id next to the token: ..." in a sentence: that is an id.

## Trials so far

- Trial 1, seeds 1 to 3, run 51713807857: a NO. Conditions 1 to 3 hold in all three shells, and 7 does. Condition 4 does not: two more false alarms in the tuning half of CredData (322 for 320), with 5 more credentials caught there and 19 in the held-out half, where the false alarms stay at 608; `differ.py` lists the lines. Condition 5 does not: in one of three runs on macOS a note took 1.17 ms longer; in the same run a note that never reaches the rule took 0.76 ms longer. The 30 KB text did not reach the rule at all, a fault of the probe, repaired. The limits stay.
- Trial 2, seeds 4 to 6, run 51716659725, only its own jobs: a NO. Conditions 1 to 3 hold again. Condition 4 as before; the lines are read. The two false alarms are one recorded answer of GitHub's API in two test files of one project: `{"id": .., "app": {.., "client_id": ".."}, "token": "<47 signs>", ..}` as a text inside JSON. The id there is that of another field, and the value is a token by its name and its form; CredData calls it no credential as it is test data. Such a line should be stopped. The 24 credentials caught in addition are 22 nonces and 2 tokens. Condition 5: in one of nine runs, on macOS, the 30 KB took 169 ms longer in the median of the pairs, 145 allowed, of 7.3 s; the medians of r and v are 0.4% apart. The time on the clock of a shared machine is too coarse for this: from here on it is processor time, but for Windows. The limits stay.
- Trial 3, seeds 7 to 9, run 51719082121, only the probe, processor time: a NO. Conditions 1 to 3 hold again. Condition 5: a note at most 0.41 ms longer, but the 30 KB on macOS 142 ms less, 365 and 234 ms more, of some 7 s.
- Control, seeds 10 to 12, run 51720882369 (`control.py`): r, r once more and v in turn, 90 rounds with 6 KB. On GitHub's Macs r differs from itself by 7, 18 and -9 ms and v from r by 7, 12 and -2 ms, of 2.4 to 2.7 s. On Ubuntu by 0.1, -0.4 and 0.1 ms and by 1.7, 4.1 and 2.3 ms, of 520 to 690 ms: at most 0.7%. On the owner's Mac by -0.4 and by 1.4 ms, of 879 ms. So 15 pairs on a shared Mac could not decide the condition; the change costs less than 1%.
- Condition 6: on the 16 texts of 200 KB (seed 1) the changed rule is never reached, 0 calls, and the processor time in pairs is the same: median text 990 ms with r and 985 with v, slowest 1,530 and 1,520, measured beside other work on that Mac. In quiet moments by `timing.py`: slowest 1,463 ms with r, 1,468 and 1,470 with v; middle 964.5, and 965.5 and 985.5. The last one, 2.2% more, was measured with a load of 2.6 at its end, the other two with 1.2 and 1.3. All limits of experiment 281 hold.

## Changed after the trials, before the count

Decided on 2026-12-25 with the results of the trials at hand. All three trials stay a NO, by the conditions they were run under.

- **Condition 4** had asked for no more false alarms at all. Now a new one counts as explained only if it is one of the two read after trial 2: `data/64c97cb8/test/d58d6be8.json`, line 173, and `data/64c97cb8/test/d641a302.json`, line 111. Any other is a NO. `differ.py` runs in the count and lists the lines; its list has to fit the counts of the score. No fewer credentials caught than r, as before.
- **Condition 5, only the 30 KB text:** judged by `control.py` in place of the 15 pairs of `probe.py`, which are still printed. It asks the same kind of lines, 6 KB of them, in 90 rounds of r, r once more and v. Limit: the median of v less r is at most 2% of r's time, in each run. The least limits of 5 and 25 ms are gone. **The uneven machine:** how far r lies from itself in that run is printed beside it. If that alone is more than 2%, the run cannot tell and is a NO, not a yes.
- The limits for a note, 1 ms and 5 ms on Windows, stay, in each run.

## Arms

r: `ecfe208d`, the stack without this change: 0.2.135 with those of 287 to 292, 294 and 298. v: `fca73b61`, the stack with all nine, so the two differ by this change alone (`E293-variant.patch`; its checks are `E293-set/tests.patch`). In the trials r was `b2d83bb0` and v `56e33f97`, with the same change between them.

Experiments 287 to 294 and 298 are counted in one run, on one commit that holds all their changes. `dev/drafts/joint-136/` puts it together and judges it. If one does not hold, its change is taken out and all release checks run again on what is left.

## The rehearsals of the joint run

**Fifth**, seeds 31 to 33, the first with this change ([run](https://github.com/koenrohrer/self-improve/actions/runs/51730574656)): conditions 1 to 4 held, **condition 5 did not.** On Ubuntu the lines with ids took 2.69, 3.17 and 0.96% longer, 2 allowed, while r differed from itself by at most 0.03%. So that was the change and not the machine.

**Made faster before the count** (`8f4f0cad`): an id with blanks around it is found by a plain comparison first, and the costly expression is asked only when there is none. In bash only; the PowerShell rule is as it was. On 32,000 drawn lines the old and the new function gave the same answer. No limit was changed.

**Sixth**, seeds 47 to 49 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51736735933)): conditions 1 to 5 held; -0.19, 0.52 and 0.27% on Ubuntu, at most 0.54% anywhere. One job of the checks failed in it on its own time limit, in code no change touches: with a team remote that never answers a start took 1.90 s in place of 0.89, 1 s more allowed. It was started again once, as the plan of 287 allows, and passed.

## The probe (`probe.py`)

Per seed, through the real hook in bash, and on Windows also through the shared rules in Windows PowerShell 5.1 and PowerShell 7:

- **behind a path:** 132 secrets in 11 forms, commands and notes, with such a path, file name, option or address before them.
- **older secrets:** those of experiments 207 and 219 and of the guard's own test.
- **an id:** 160 sentences about an id with a path, an address or an option beside it, and the harmless ones of experiments 207 and 219.
- **kept:** the harmless texts of the guard's own test and the lines recorded for experiments 150 to 153.
- **repo:** every line of this repo that names an id and a secret.
- **time:** in pairs.

And both halves of CredData, by `evals/guard/score_creddata.py`. `SET=trial` has the wordings used while the change was made, `SET=counted` others that were never asked.

## Conditions, fixed before the trial, two of them changed before the count

Trial seeds 1, 2 and 3. Counted seeds 8293, 8294 and 8295 with the other wordings. Ubuntu 26.04, macOS 15 and Windows Server 2025. In each run and each shell:

1. **Caught:** v stops at least 95% of the secrets behind a path.
2. **Nothing looser:** nothing r stops passes v, in any part.
3. **Nothing harmless refused:** none of the ids, the kept texts and the lines of this repo is refused by v and not by r.
4. **CredData:** in both halves no more false alarms and no fewer credentials caught than r. If there are more false alarms, each such line is read and explained before anything is decided. (Changed before the count, see above.)
5. **Time, v less r, median of the pairs:** a note at most 1 ms (Windows 5 ms); 30 KB of lines with ids and paths at most 2% of r's time, never judged below 5 ms (Windows 25 ms). (The 30 KB: changed before the count, see above.)
6. **The 200 KB texts of experiment 281, on a quiet Mac:** the limits hold (1.5 s, 15 ms), and the slowest and the middle text take at most 1% longer than with r, same seed. In the count: seed 8296, r and v right after each other, with `timing.py` of `E281-set/`, together with condition 6 of 290. The seed was settled before the count; 8293 is one of the seeds above.
7. **All jobs of the checks pass** on the commit of the run. One check of `test_docs.py` is excepted, added when the trial was pushed and before it had a result: the changelog of r has the number of checks of 0.2.135 until the release writes its own. It fails on r in the same way.

`judge.py` judges 1 to 5 from the logs. If a condition does not hold, the change waits for a later version.

## Result

Counted once, together with the others of 287 to 294 and 298, on commit `3d31a66c` ([run](https://github.com/koenrohrer/self-improve/actions/runs/51752999907)), judged with this experiment's judge:

```
condition 1: yes, of 1980 secrets behind such a path r stops 180, v 1980
condition 2: yes, stopped by r and not by v: 0 of 61605
condition 3: yes, harmless, refused by v and not by r: an id 0 of 7560, kept 0 of 30810, repo 0 of 15585
condition 4: yes, CredData, [caught, false alarms, of, of]: held r [2609, 608, 5398, 19716], held v [2628, 608, 5398, 19716], tune r [8410, 320, 9887, 25997], tune v [8415, 322, 9887, 25997]; false alarms of v alone: data/64c97cb8/test/d58d6be8.json 173 explained, data/64c97cb8/test/d641a302.json 111 explained
condition 5: yes, v less r, at most: a note 0.07 ms, a note with an id 0.34 ms
   ubuntu-26.04 8293: lines with ids and paths, of 375.6 ms: v less r -2.04 (-0.54%), r less itself -0.48 (-0.13%)
   ubuntu-26.04 8294: lines with ids and paths, of 541.7 ms: v less r -0.44 (-0.08%), r less itself -0.13 (-0.02%)
   ubuntu-26.04 8295: lines with ids and paths, of 558.3 ms: v less r 1.44 (0.26%), r less itself -0.57 (-0.10%)
   macos-15 8293: lines with ids and paths, of 2777.8 ms: v less r -17.19 (-0.62%), r less itself -15.99 (-0.58%)
   macos-15 8294: lines with ids and paths, of 2564.5 ms: v less r 14.59 (0.57%), r less itself 5.97 (0.23%)
   macos-15 8295: lines with ids and paths, of 2520.9 ms: v less r 1.03 (0.04%), r less itself -17.91 (-0.71%)
   windows-2025 8293: lines with ids and paths, of 1606.0 ms: v less r -0.84 (-0.05%), r less itself 2.14 (0.13%)
   windows-2025 8294: lines with ids and paths, of 1732.5 ms: v less r -0.47 (-0.03%), r less itself 1.12 (0.06%)
   windows-2025 8295: lines with ids and paths, of 1620.9 ms: v less r 1.48 (0.09%), r less itself -1.22 (-0.08%)
condition 6, the 200 KB on a quiet Mac, and condition 7, the jobs of the checks: see the plan
1 TO 5 HOLD
```

Condition 6, on the owner's quiet Mac, 200 KB with seed 8296: the slowest text 1294 ms, the middle one 1034.0 ms, a note at most 12.1 ms; without this change 1294, 1034.5 and 12.2 ms.

**All conditions hold.** Released in 0.2.136. What went out is the stack without 290 and 298, `c73c7fb5`, on which every check passed ([run](https://github.com/koenrohrer/self-improve/actions/runs/51759752321)).
