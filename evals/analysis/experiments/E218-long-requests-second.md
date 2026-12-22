# Experiment 218: long requests on every system, second attempt

## Question

When more notes are saved than a session starts with, some topics wait outside it, and the hook that looks at each request names the file of a topic the request is about. For that it replaces every odd character in the whole request at once. The bash 3.2 of a Mac needs seconds for this from some 4,500 letters on, and the
hook is stopped after 5: a request with a pasted log then gets no reminder and no saved topic. Can the same be done in time, with the same result?

## Arms

- **r:** 0.2.128. **v:** `E218-variant.patch`: what experiment 217 had, and one change more. With bash 3.2 the replacement goes word by word. **New:** while a request is looked at, bash compares bytes and not characters (`LC_ALL=C`), and a curly apostrophe is made a plain one first.

## Seen before the plan

Experiment 217 kept its promise on the Macs (at most 0.9 s, before 12 to 22) and named the same topics everywhere, but its third condition failed in all three runs on Ubuntu (2.8 to 4.6 s, limit 2) and in one on Windows (4.05 s, limit 4), with r as with v: long requests are slow there too, for another reason. About sixty patterns read the whole
request, and each takes 30 to 70 ms when bash counts characters. In a trial on GitHub's Ubuntu 26.04, 24.04 and Windows Server 2025, 24 requests on each of six machines, `LC_ALL=C` alone gave every time the same answer; the longest took 0.04 to 0.11 s instead of 2.6 to 4.3 on Ubuntu, and 1.0 to 1.3 instead of 4.2 to 4.5 on Windows. Looking at less of the request gave other answers for 9 or 10 of 12 long ones, so that
is not done. On the user's Mac 60 requests got the same answer as with 217's version, in at most 0.2 s.

On Windows this holds where a language is set, as in the probe (`LANG=en_US.UTF-8`). Without one bash compares bytes there already: on three more machines 40,000 letters took 1.1 to 1.4 s with r and with v.

Found on the way: where no language is set, as in a program that was not started from a terminal, "I’m", "don’t" and "that’s" with a curly apostrophe were not recognised on a Mac.

## Counting

`E218-probe.py`, per seed: 60 made-up requests in a home with six topics that wait outside the session: 30 of 100 to 2,000 letters and 30 of 4,000 to 40,000, mixed from requests of `batch2.json` and words of a build log with quotes, umlauts, patterns and line breaks; in 6 of 10 a topic's name or its words. Compared: the
whole answer of the hook, the topics it names, the time. On a Mac r is not run on requests over 6,000 letters, because each would take up to minutes; they are counted as late, and r is timed there at 4,500 and 6,000 letters instead. SEED 2181, 2182 and 2183 on GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15 and on the
user's Mac: 12 runs.
And eight statements with a plain and with a curly apostrophe, with a language set and with none: how many get the same answer both ways.

## What follows, fixed beforehand

**Released as 0.2.129** if all of these hold in every run:
1. every short request gets the same answer with r and v;
2. wherever both were run, v names every topic that r names and no other;
3. no request takes more than 1.5 seconds with v (on Windows 3);
4. on the Macs r takes more than 5 seconds for 6,000 letters: otherwise there was nothing to repair;
5. with v all eight statements get the same answer with either apostrophe, with and without a language, and with r on the Macs not all do;
6. the script checks pass on Ubuntu, macOS, the user's Mac and Windows; the count in the changelog is written with the release and is left out here.

## What this cannot show

How often requests are that long in daily use was not counted. The other hooks are given such texts too; they were not part of this.

## Result

Run on 2026-12-22 on GitHub's machines (run 51104450565) and on the user's Mac, after the plan was pushed (`data/e218_long_requests_second.json`). All 360 short requests got the same answer with r and v, and no topic was named by only one of them. The longest request took at most 0.31 s with v on the Macs, 0.11 s on Ubuntu (r 3.85 to 5.08) and 1.19 s on Windows. With no language set r gave 3 of 8 statements with a curly apostrophe the same answer on the Macs, v all 8. r took 5.4 to 8.5 s for
4,500 letters on the Macs and 12.2 to 19.2 s for 6,000. Script checks: 1075 on Ubuntu, 1067 with bash 3.2, 1012 on Windows; the guard's 291 everywhere.

All six conditions hold: released as 0.2.129.
