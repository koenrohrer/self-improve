# Experiment 244: remembering requests no longer slows the next one down

Written and committed, with the variant patch and the probe, before the counted run.

## Question

The prompt hook keeps the plain words of up to 300 short requests in `seen.log` and compares each new one with all of them, to notice a routine that comes back in another session. The user waits for that at every such request. Can it take a fraction of the time and still find exactly the same repeats?

## Arms

- **r:** 0.2.131 with the changes of experiments 234, 235, 236 and 239 to 243. The trials below were made on `ci/e241`, before 242 and 243.
- **v:** `E244-variant.patch`, three lines in `lib/prompt.sh`. Before a remembered line is taken apart, the hook looks whether it can match at all: it has to hold the new request's first plain word and one more of its words, or its opening of four words. Every other line is skipped. What is left goes through the same comparison as before.

Why this can lose nothing: two requests are alike when their openings are the same, or when their first words are the same and at least 60% of the shorter one's three to eight words, so two or more, are shared. Each of these is text that stands in the line itself. The check only asks whether it is there, not where, so it lets too many through and never too few.

## Seen before the plan

On GitHub's machines (`ci/slow-log-1`), a home of its own, medians of 15, each the best of three calls. The log was written by the hook itself from made-up requests:

| ms, by lines in the log | 0 | 100 | 300 |
|---|---|---|---|
| Ubuntu 26.04 | 12 | 103 | 279 |
| macOS 15 | 21 | 204 | 562 |
| Windows Server 2025 | 51 | 230 | 582 |

A question or a request with fewer than three plain words is not looked up and takes the same time with any log. Of 333 made-up requests 300 were kept. On the user's Mac one such request took 291 ms with 300 lines and 21 with one.

Where the time goes, for 300 lines on Ubuntu, macOS and Windows: reducing each line to its plain words again 221, 328 and 322 ms, splitting it into its fields 17, 88 and 66, reading the file 5, 10 and 30, comparing 10, 14 and 12. Looking for one word in every line takes 2 to 4.

Three variants were tried side by side (`ci/slow-log-2`, seed 31). v as it is gave the same answers and files in 528 requests on each system. Reading the file in one go saved about 20 ms more on Windows, but files or answers differed there in 113 and 3 of 528 requests, so it was dropped. A quicker test for small words gained nothing there. It would halve the largest step where all lines are of one kind, but on a Mac it takes the Turkish capital İ for an i where r does not, so 221 of 16,000 texts made of odd words came out differently; it was dropped as well.
In that run the probe prepared its logs with one script file that four series wrote at the same moment, so the series were not the same on each machine; and its request for "all of one kind" was not one the hook looks up. Both were repaired before the trials below.

Trial of the probe as planned (`ci/slow-log-3`, seeds 41, 42, 43 on GitHub's three systems, 9 runs): **no answer and no file differed in 4,752 requests**, of which r called 398 to 401 of 528 a repeat, put 221 to 233 on the done-once list and raised 46 to 51 for a third session; the counts were the same on every system. In ms, the medians of the three runs:

| | Ubuntu, r and v | macOS, r and v | Windows, r and v |
|---|---|---|---|
| empty log | 9.4 and 9.5 | 15.6 and 15.8 | 68.7 and 68.9 |
| 100 lines | 86 and 16 | 140 and 23 | 292 and 101 |
| 300 lines | 230 and 25 | 359 and 39 | 747 and 150 |
| 300 lines, all of one kind | 252 and 258 | 440 and 422 | 815 and 824 |

In the last row the differences in pairs were 3 to 10 ms on Ubuntu and Windows, 1 to 2%, but 4, 19 and 43 ms on macOS, 1, 4 and 7%, with only five requests a run. That is the noise of those machines: by themselves the three lines take about 4 ms for 300 such log lines on the user's Mac, where r takes about 290 in all. The limit of 5% stayed as it was, but how it is measured was changed after these trials: twelve calls of the same request, three times each, and the fastest of the 36 counts.
On macOS (`ci/slow-log-5`, seeds 47, 48, 49) v was slower by 0.3, 10 and 1.3% that way, median 1.3; with twelve requests and the difference in pairs (`ci/slow-log-4`, seeds 44, 45, 46) it had been 0, 10 and 4%.

Every script check passed on Ubuntu, macOS and Windows on this patch, four new ones with them; `docs` failed over the changelog's check count only. The new checks were tried against two faulty versions: r fails the one for the time, and v without the look for the opening fails the one for that.

## Counting

`E244-probe.py <plugin of r> <plugin of v>` with SEED 2441, 2442 and 2443, not used before (not 1, 9, 31, 32, 41 to 49), on GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15 and on the user's Mac: 12 runs. `series` and `time` can run as two jobs.

1. **series:** 12 series of 44 requests go to r and v, each in a home of its own. How many there are of each kind is fixed, the order is random: new ones, the same again in another session and in the same one, the same opening with another end, words of a remembered line, a word said twice, signs that mean something to a shell, and a line taken off the done-once list by hand, then asked again.
   The log starts with 57 lines, 10 of them such as nobody expects: capitals, missing fields, small words, signs, letters outside ASCII; in some series with Windows line ends, a byte-order mark, or no end of the last line. A skill covers one of the things asked for. After every request what r and v printed, their exit status and every file in both homes are compared.
2. **time:** nine requests that the hook looks up, with 0, 100 and 300 remembered lines, and one with 300 lines that are all of its own kind, twelve times, which is the worst case for v: nothing can be skipped. r and v take turns, each time the best of three calls, on the same files; for the worst case the fastest of all 36.

## What follows, fixed beforehand

This comes out together with the others of the same run. Each is stacked on the one before: if it does not hold, it and those behind it are left out and tested again.

**Released in 0.2.132** if all of these hold in every run:

1. no answer and no file differs, over 528 requests of which r calls at least 200 a repeat, puts at least 100 on the done-once list and raises at least 10 again for a third session;
2. neither prints an error text;
3. on each system, the median of the three seeds: with 300 lines v takes at most a third of the time of r;
4. on each system, the median of the three seeds' differences, v less r: with an empty log at most 5 ms (10 on Windows, where a program start alone varies by more), and in the worst case at most 5% of the time of r;
5. every script check passes on all systems; the count in the changelog is written with the release and is left out here.

## What this cannot show

- Real logs. The requests are made up; somebody whose requests all begin with the same word and share a second one gains less, down to nothing in the worst case.
- Whether the repeats that are found are the right ones. v finds what r finds.
- The done-once list, at most 15 lines, is compared the slow way as before.

## Result

Run on GitHub's machines (run 51163230118) and on the user's Mac, after the plan was pushed (`data/e244_a_full_request_log.json`). In 6,336 made-up requests no answer and no file differed. With 300 remembered requests the hook took 157, 407 and 625 ms on Ubuntu, macOS and Windows with r and 20, 43 and 139 with v, on the user's Mac 321 and 34. Script checks: 1254 on Ubuntu, 1246 with bash 3.2, 1191 on Windows.

Every condition holds: released in 0.2.132. Together with experiments 234, 235, 236, 239, 240, 241, 242, 243, 245, which were tested side by side with it: the owner has asked for several changes in one version.
