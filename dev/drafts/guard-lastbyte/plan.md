# Experiment NNN: a letter with the byte A0 in the secret guard, on Windows

Written and committed, with the patches and the probe, before the counted run. Built on 63e02a44 (`side/guard-gaps-1`): the patches need `dev/drafts/guard-gaps` first.

## Question

With no language set, `=~` in Git Bash looks at single bytes and takes A0 for a blank. "à", "נ", some Chinese letters and some emoji hold that byte. The guard stopped reading a password there, so the rest of it was too short to count. Can that be closed without refusing one harmless line more and without a slower call? Do `try.sh` and `sessions.sh` have the same fault?

## Arms

- **r:** the plugin of 63e02a44. **v:** r with `plugin.patch`.
  - The guard: every text it judges goes through `plain_signs`, which already turns real blanks into plain ones. What is left of A0 there belongs to a letter, and becomes A1 ("à" is read as "á"). One line, in Git Bash only. The text is judged, never shown.
  - The two patterns for a project's folder name (`SCOPE`, `INFOLDER`) name their blanks one by one. They failed with a UTF-8 language set too, because the guard sets `LC_ALL=C` itself.
  - `try.sh` and `sessions.sh`: patterns that read a word up to its end name their blanks one by one. In `sessions.sh` that is the plain blank: line ends and tabs of the command are plain blanks already when the function gets it.
- No other rule of the guard is touched. `secret-guard.ps1` works on letters, not on bytes, and is not changed.

## Seen before the plan

RUNS

## Counting

`probe.py`, per seed, with no language set and with C.UTF-8:
- 78 made-up secrets in 13 forms (written, by a command, saved already, as `\uXXXX`, in and behind a project's folder), each asked with a letter that holds A0 and with the one next to it, which holds A1. Five such pairs: Latin, Hebrew, two Chinese, emoji.
- 43 harmless calls with each of the five pairs.
- 18 cases of single functions in `sessions.sh`, `try.sh` and `own.sh`, each with "à" and "á".
- Real text: the 11 translations of git itself with at least 50 lines that hold the byte, 12,030 lines, through `--scan`.
- The time of nine ordinary calls, 31 pairs each.

Three seeds that were not used before, on Windows Server 2025, Ubuntu 26.04 and macOS 15.

## What follows, fixed beforehand

**Released in 0.2.N** if all of these hold in every run:
1. guard, v: "stopped with A0" is the same as "stopped with A1", nothing is "missed with A0 alone", and v stops no fewer with A1 than r;
2. guard, v: "refused by v, not by r" is empty, and so is "by v only" for every file of real text;
3. helpers, v: no other answer with A0 for a case that begins with "sessions" or "try", and no other answer than r with A1;
4. on each system the median of the three seeds' differences, v less r, is at most 1 ms for each call under 30 KB (on Windows 5), and at most 10% for those of 30 KB;
5. the new checks fail with r on Windows and pass with v on all systems; the script checks pass; the count in the changelog is written with the release.

## What this cannot show

The secrets are made up. Only GitHub's Windows was measured. CredData was not run again: outside of Git Bash v differs from r only in how two patterns name their blanks.
