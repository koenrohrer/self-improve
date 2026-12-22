# Experiment 230: a long paste on Windows

Written and committed, with the variant patch and the probe, before the counted run. Item 40 of `dev/IMPROVEMENTS.md`.

## Question

The hook that looks at each request takes seconds on Windows when the request holds a long paste, on every such request. Can it be done in under a second, with the same answer?

## Arms

- **r:** 0.2.132. **v:** `E230-variant.patch`, only for Git Bash: the start and the end of a long request are cut out of the input without a pattern that walks over all of it, and of a request over 40,000 characters the first and the last 6,000 are looked at; elsewhere it stays at 16,000. When the cut cannot be certain, because another long field follows
  the request, the old way does it.

## Seen before the plan

Each step timed on three of GitHub's Windows machines: one pattern over the whole 500 KB took 0.74 to 0.89 s, reading the input 0.04, all other steps under 0.01. A first version with that step alone replaced: 2.3 to 1.5 s on the slowest of four machines, 1.3 to 0.9 on the fastest. A second one, which looked at 8,000 characters from each end: 1.5 to 2.9 s before, 0.6 to 1.2 now on four other machines, the two slowest just over a second. So this version looks at 6,000 of a request over 40,000. A shorter one is still read whole: in a trial for experiment 218, looking at 6,000 from each end of requests of 20,000 to 40,000 characters gave other answers for 9 or 10 of 12. On a Mac the new way was
0.1 s slower, so it is for Git Bash only. Seeds 1 to 9 were used for trials.

Experiment 223 ran this before, on 2026-12-22 with the seeds 2211 to 2213. Every condition held in all 12 runs. It was not released, because it stood on experiment 221, which failed, and the commit with the plans had said that what stands on a failed one is not released from that run. The variant is the same here, on a base without 221; the seeds are new.

## Counting

`E230-probe.py`, per seed:
1. 48 made-up inputs of 30,000 to 300,000 characters with quotes, backslashes, umlauts, text that looks like the next field, requests without a blank, fields of 2 to 60,000 characters behind the request: what v takes out by its new way against what v takes out by the plain way;
2. the whole hook with r and v on 40 requests from `batch2.json`, 30 of them with 110 to 520 KB of a log in the middle, ten of those with a rule at the end: exit status, answer, errors, names of the files;
3. a short request and one of 500 KB, 15 times each, the arms by turns.

SEED 2301, 2302 and 2303 on GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15 and on the user's Mac: 12 runs.

## What follows, fixed beforehand

**Released as 0.2.133** if all of these hold in every run:
1. all 48 requests come out the same, on Windows 24 of them by the new way, elsewhere none;
2. all 40 requests get the same answer and leave the same files with r and v, none with an error, at least 10 with an answer;
3. on Windows the median for 500 KB is under 1 second with v and lower than with r; elsewhere it is at most 25 ms higher than with r;
4. a short request takes at most 5 ms longer with v than with r, on Windows 15;
5. the script checks pass on Ubuntu, macOS, the user's Mac and Windows; the count in the changelog is written with the release and is left out here.

## What this cannot show

A rule that stands between 6,000 and 16,000 characters from either end of a long request was noticed on Windows before and no longer is; Claude still reads it. How often that happens was not counted. GitHub's machines are servers; a laptop may be slower or faster.

## Result

Run on GitHub's machines (run 51122290726) and on the user's Mac, after the plan was pushed (`data/e230_a_long_paste.json`). On Windows the median for a 500 KB paste went from 2.1 to 2.9 s to 0.7 to 0.9 s; elsewhere it stayed. All 48 requests per seed were taken out of the input alike, and all 40 requests got the same answer. Script checks: 1095 on Ubuntu, 1087 with bash 3.2,
1032 on Windows; the guard's 291 everywhere.

Every condition holds: released in 0.2.131. The plan names 0.2.133. The owner has since asked for several changes in one version, so what was tested side by side (this one and experiments 228, 229, 231, 232, 233) comes out together.
