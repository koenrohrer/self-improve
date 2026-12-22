# Experiment 217: long requests on a Mac

## Question

When more notes are saved than a session starts with, some topics wait outside it, and the hook that looks at each request names the file of a topic the request is about. For that it replaces every odd character in the whole request at once. The bash 3.2 of a Mac needs seconds for this from some 4,500 letters on, and the
hook is stopped after 5: a request with a pasted log then gets no reminder and no saved topic. Can the same be done in time, with the same result?

## Arms

- **r:** 0.2.128. **v:** `E217-variant.patch`: with bash 3.2 the replacement goes word by word. A newer bash runs the line it ran before.

## Seen before the plan

Found by the session that builds the track record; seen again on the user's Mac with 0.2.124: 0.1 s at 900 letters, 0.6 at 1,900, 3.7 at 3,800, 11.2 at 5,700. With v 0.2 s at 41,000. Trials of the probe with SEED 5 and 6 on that Mac: short requests all the same, no long one late with v.

## Counting

`E217-probe.py`, per seed: 60 made-up requests in a home with six topics that wait outside the session: 30 of 100 to 2,000 letters and 30 of 4,000 to 40,000, mixed from requests of `batch2.json` and words of a build log with quotes, umlauts, patterns and line breaks; in 6 of 10 a topic's name or its words. Compared: the
whole answer of the hook, the topics it names, the time. On a Mac r is not run on requests over 6,000 letters, because each would take up to minutes; they are counted as late, and r is timed there at 4,500 and 6,000 letters instead. SEED 2131, 2132 and 2133 on GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15 and on the
user's Mac: 12 runs.

## What follows, fixed beforehand

**Released as 0.2.129** if all of these hold in every run:
1. every short request gets the same answer with r and v;
2. wherever both were run, v names every topic that r names and no other;
3. no request takes more than 2 seconds with v (on Windows 4);
4. on the Macs r takes more than 5 seconds for 6,000 letters: otherwise there was nothing to repair;
5. the script checks pass on Ubuntu, macOS, the user's Mac and Windows; the count in the changelog is written with the release and is left out here.

## What this cannot show

How often requests are that long in daily use was not counted. The other hooks are given such texts too; they were not part of this.

## Result

Run on 2026-12-22 on GitHub's machines (run 51098500457) and on the user's Mac, after the plan was pushed (`data/e217_long_requests.json`). **Not released: condition 3 does not hold.** The longest request took 2.76 to 4.64 s with v on Ubuntu in the three runs (limit 2) and 2.64 to 4.05 s on Windows (limit 4, one of three over it). r took 2.81 to 4.73 and 2.73 to 4.17 s there: v changes nothing on these systems, and the plan had taken for granted that they are fast.

On the Macs the longest took 0.15 to 0.9 s with v. All other conditions hold in all 12 runs: the short requests got the same answer, and no topic was named by only one version. Experiment 218 is the second attempt.
