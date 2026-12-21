# Experiment 191: a secret written in brackets

Written and committed, with the variant patch and the probe, before the counted run.

## Question

The guard takes anything in `<...>` or `{...}` for a placeholder. 0.2.115 named one case of it (a note with a token in angle brackets, sent to Codex or
Copilot). Looked at more closely it holds for every write to a note: `password: <a real password>` is saved. Does a secret in brackets get stopped when the
guard judges a generated-looking value without its brackets, and do real placeholders stay allowed?

## Arms and change

Arm r is 0.2.115. Arm v is the same with `E191-variant.patch`:
- A value in brackets that looks generated is judged once more without them. The text itself is judged as before, so nothing that is stopped now can get through.
  Short values (8 to 15 characters) only in `<...>`: `{name1}` is how code writes a variable.
- `<` and `>` written as JSON escapes get a second look as the characters they are.
- Eleven local variables in `si.sh` that nothing used are gone. No behaviour hangs on them.

## Seen before the plan

The patch was shaped on seed 191 of the probe, its 28 placeholders and 97 lines of this repo: in arm r 0 of 110 secrets were stopped once they stood in plain
angle brackets. None of that counts. No other seed has been run, nor any file outside this repo.

## Counting

`E191-probe.py` with SEED 1911, 1912 and 1913, on GitHub's Ubuntu 26.04, Ubuntu 24.04 and macOS 15 and on the user's Mac: 120 made-up secrets per seed, bare and
in each kind of bracket, counted among those that arm r stops in the same quotes without brackets. Files: `/usr/share/doc`, `/usr/lib/python3` and `/etc` on
the Linux machines (up to 6,000 lines with a bracket, a digit and the name of a secret), this repo on the others. And `dev/test_si.py`,
`dev/test_secret_guard.py` with new cases for this change, their old cases unchanged.

## What follows, fixed beforehand

**Released as 0.2.116** if all of these hold on every system and seed:
1. Long secrets (alnum, hex, base64): in every kind of bracket arm v stops at least 90% of them. Passwords of 9 to 15 characters: at least 60% in `<...>`, quoted
   or not. In no kind of bracket does arm v stop fewer than arm r.
2. Of the 28 placeholders arm v refuses none that arm r allows.
3. In the files no line that arm r refuses is let through by arm v, and of the lines only arm v refuses, those that hold no value are at most 1 in 200 of all
   lines. Each of them is read.
4. Every script check passes.
5. An ordinary note takes at most 10 ms longer in the median, and 100 KB of markup less than 5 seconds.

Otherwise it is not released, and the gap stays named in the changelog and the limits.

## What this cannot show

How often people write a secret in brackets. A short password in braces, one without a digit, and `<hunter2>` (seven characters) still pass. Not run: Windows, and
the public credential set of `evals/guard`, which would have to be downloaded.

## Result

Run on 2026-12-21 on GitHub's machines (run 50909558294) and on the user's Mac, after the plan was pushed (`data/e191_secrets_in_brackets.json`).

| | Ubuntu 26.04 | Ubuntu 24.04 | macOS 15 | the user's Mac |
|---|---|---|---|---|
| long secrets in plain brackets, arm r | 0 | 0 | 0 | 0 |
| arm v, the worst seed and bracket | 72 of 73 | 72 of 73 | 72 of 73 | 72 of 73 |
| passwords of 9 to 15 characters in `<...>`, arm v, worst | 17 of 20 | 17 of 20 | 18 of 20 | 18 of 20 |
| placeholders refused, r and v | 0 and 0 of 28 | 0 and 0 | 0 and 0 | 0 and 0 |
| lines in files only arm v refuses | 0 of 1,319 to 1,343 | 0 of 639 | 1 of 207 | 1 of 207 |
| `dev/test_si.py` | 979 of 979 | 979 of 979 | 972 of 972 | 972 of 972 |
| `dev/test_secret_guard.py` | 237 of 237 | 237 of 237 | **235 of 237** | **235 of 237** |

The one line is a made-up secret in this experiment's own new checks. **Not released: condition 4 does not hold.** On both Macs two older checks failed: a 250 KB file took 9
to 11 seconds and a 200 KB one more than 30. With bash 3.2 the new step searched long stretches between brackets again and again. A hook is stopped after 10 seconds, and then
the write goes through, so a slow guard is an open one.

Found on the way, in the released guard too: with bash 3.2, 200 KB of short lines with a secret at the end take more than 20 seconds. The older checks had only long texts whose
secret has a known opening, which is found at once.

Departures: none.
