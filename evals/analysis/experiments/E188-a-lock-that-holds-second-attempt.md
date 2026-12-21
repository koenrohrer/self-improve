# Experiment 188: a note lock that holds on Ubuntu 26.04, second attempt

Written and committed before the counted run. A declared second attempt of experiment 187, whose result was written up and committed
first. No counts are carried over: every job runs again.

## Question, change and material

As in experiment 187, unchanged: arm r is 0.2.112, arm v the same with `E188-variant.patch`, which is `E187-variant.patch` byte for byte; the
probe and the jobs (`E188-probe.py`, `E188-checks.yml`) are the same, with the checks from the same commit 7d0b5e0.

## Why a second attempt

Experiment 187 met four of its five conditions. The fifth asked for every check to pass on every system, and a speed check that has nothing to do with
the lock took 80.2 ms on GitHub's macOS machine, where 80 is the limit. A shared virtual machine cannot be held to a stopwatch: its speed is not
the plugin's. What the check guards, the time a user waits, is decided on machines where it means something.

## What follows, fixed beforehand

**Released as 0.2.113** if all hold:
1. In v no note is missing that was answered "Saved", on any system.
2. On Ubuntu 26.04 r has more trials with a lost note than v, by an exact one-sided test at p of 0.01 or less.
3. In v at most 1 in 1,000 notes is refused with "Not saved".
4. The median of the four machines' median trial times on Ubuntu 26.04 is in v at most 1.2 times that in r.
5. Both test files pass in full on v on Ubuntu 26.04, on Ubuntu 24.04 and, run for this experiment, on the user's Mac (macOS 26). On GitHub's macOS 15
   machine every check passes except that these three speed checks may miss their limit there: "page: nine full files and a 1,500-line log
   build in under a second", "large paste: a 500 KB prompt gets its line quickly", "cue: with 120 told lines a request that touches none takes
   under 80 ms". Any other miss there fails the condition.

There is no third attempt on this patch: if a condition fails, the lock is looked at again from the start.

## What this cannot show

As in experiment 187: how often real sessions save in the same instant; Windows; network drives; a real Claude Code session.
