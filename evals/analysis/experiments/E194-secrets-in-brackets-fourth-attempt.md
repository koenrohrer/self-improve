# Experiment 194: a secret in brackets and long texts, fourth attempt

Written and committed, with the variant patch and the probe, before the counted run. A declared fourth attempt, after experiments 191 to 193, whose results are in this folder. No counts are
carried over: everything runs again, with seeds that have not been run.

## Arms and change

Arm r is 0.2.115. Arm v is the same with `E194-variant.patch`. What is new against `E193-variant.patch` is one condition: the rules that judge one line at a time are only asked about a line that
holds a ":", a "=" or a "(". Each of them needs one of the three, so no verdict can change.

## Seen before the plan

On the user's Mac 200 KB of the probe's kind took 0.9 seconds instead of 3.9. Five pieces of 200 KB from the repo's own documents took 0.3 to 2.2 seconds, and up to 6.2 in arm r. The guard's own checks: 242 of 242.

## Counting

`E194-probe.py` with SEED 1941, 1942 and 1943, on the systems and files of experiment 191, and the script checks. New in the probe: twelve pieces of 200 KB from the repo's own
documents, four at a time, because the generated long texts hold no ":" and so flatter the new condition.

## What follows, fixed beforehand

**Released as 0.2.116** if all of these hold on every system and seed: conditions 1 to 5 of experiment 191, conditions 6 and 7 of experiment 193, and
8. none of the twelve pieces is refused for lack of time or takes over 10 seconds.

Otherwise it is not released, and the gap stays named in the changelog and the limits.

## Correction while it ran

On Ubuntu the probe's last part looked for the repo's documents under `/etc`, the last folder it is given there, and stopped with an error, after every other part had printed its counts. The
path is corrected (`E194-probe.py`) and the six Ubuntu jobs run again in full, with the same seeds. Every condition has to hold in the first reading, as far as it got, and in the second.

## What this cannot show

As in experiment 193. It is the fourth try at much the same conditions, so chance had more than one go; the new seeds and the wide margin in time are what speaks against that.

## Result

Run on 2026-12-21 on GitHub's machines (run 50914207895, Ubuntu again in run 50914965522) and on the user's Mac, after the plan was pushed (`data/e194_secrets_in_brackets.json`). Over all systems and seeds:

| | arm r (0.2.115) | arm v |
|---|---|---|
| long secrets in plain brackets | 0 | at least 74 of 75 |
| passwords of 9 to 15 characters in `<...>` | 0 | at least 17 of 20 |
| placeholders refused that the other arm allows, of 28 | 0 | 0 |
| secrets in long texts stopped, of 24 | 6 to 9 | 24 |
| long texts with a secret over 10 seconds, of 24 | 3 to 8 | 0 |
| long texts without a secret refused, of 24 | 0 | 0 |
| an ordinary note, ms | 8 to 19 | 9 to 19 |

- Files: 213 to 1,343 lines; the only line that arm v alone refuses is the made-up password in this experiment's own new checks.
- The six slow shapes: five allowed, the one full of passwords refused after 6.7 to 7.4 seconds.
- Script checks: `test_si.py` 979 of 979 on both Ubuntus, 972 of 972 on both Macs; `test_secret_guard.py` 242 of 242 on all four.

- The repo's own documents, twelve pieces of 200 KB: none refused for lack of time; the slowest took 6.1 seconds.

All eight conditions hold, on Ubuntu in both readings (the first, without the last part, is in the data file under "first reading"): released as 0.2.116. Departures: the correction
above; and in the second run, which repeated the script checks as well, one of the 972 failed on GitHub's Mac: the time limit for the prompt hook (98 ms, 80 allowed), on a machine where every call took three times as long as usual.
Both versions in turns on three such Macs took the same (medians 16 to 24 ms), and 972 of 972 passed on each. The limit now also counts how long the machine takes to start an empty bash.
