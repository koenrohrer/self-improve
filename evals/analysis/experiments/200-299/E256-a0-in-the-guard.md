# Experiment 256: a letter with the byte A0 in the secret guard, on Windows

**Counted:** r is `ed25fac2`, v is `b8781030` (branch `side/stack-133b`, one commit per change), run from the joint state `fc0400c1`. Paths under `dev/drafts/guard-lastbyte/` are paths there; the same files lie here in `E256-set/`, and what changes from r to v in `E256-variant.patch`. Counted side by side with the other changes of 0.2.133.

Written and committed, with the patches and the probe, before the counted run. Built on experiment 254 (`dev/drafts/guard-gaps`), which has to be in first.

## Question

With no language set, `=~` in Git Bash looks at single bytes and takes A0 for a blank. "à", "נ", some Chinese letters and some emoji hold that byte. The guard stopped reading a password there, so the rest of it was too short to count. Can that be closed without refusing one harmless line more and without a slower call? Do `try.sh` and `sessions.sh` have the same fault?

## Arms

- **r:** the plugin of commit ed25fac2 on `side/stack-133`, which holds one commit per change of 0.2.133 on top of 0.2.132. **v:** the commit behind it, b8781030.
  - The guard: every text it judges goes through `plain_signs`, which already turns real blanks into plain ones. What is left of A0 there belongs to a letter, and becomes A1 ("à" is read as "á"). One line, in Git Bash only. The text is judged, never shown.
  - The pattern for the memory of a project (`SCOPE`) names its blanks one by one. It failed with a UTF-8 language set too, because the guard sets `LC_ALL=C` itself. `INFOLDER` has the same class and stays: it gave the right answer in every run, because any byte that is no plain letter ends the folder's name there.
  - `try.sh` and `sessions.sh`: patterns that read a word up to its end name their blanks one by one. In `sessions.sh` that is the plain blank: line ends and tabs of the command are plain blanks already when the function gets it.
- No other rule of the guard is touched. `secret-guard.ps1` works on letters, not on bytes, and is not changed.

## Seen before the plan

Four trial runs on GitHub (51205136591 with seed 9101, 51205637421 with 9102, 51206226010 with 9103, 51207684165 with 9104), r against v, Windows with no language set: 56, 53, 56 and 58 of 78 secrets with A0 stopped by r, by v 78, 77, 78 and 78, each time as many as with A1. (The one missed in the second run is missed with "á" too, by r as well.) With C.UTF-8 r missed the 6 in the memory of a project whose folder has such a letter, v none. Ubuntu and macOS: r and v the same everywhere.

Harmless calls: one made-up line (three calls) was taken out after the first run, as "passphrase: cité2026" is a password by its form; r let it pass with "à" and refused it with "á", v refuses both. After that none of 43, then of 215, was refused by either. Real text: none of 12,030 lines by either, on three systems.

Helpers, Windows with no language set: with "à" r gave another answer than with "á" in all 2 cases of `sessions.sh`, in 9 of 10 of `try.sh` and in 2 of 6 of ask mode's lock (`own.sh`). v: only those 2 of `own.sh`, which it does not touch. A copy to another folder (`cp x /srv/datà`) was right in both.

Time, v less r, on Windows: at most 1.7 ms for a call under 30 KB; for 30 KB of French notes 2.1, 7.9, 4.7 and 1.3 ms more on 130 to 178.

The new checks with r on Windows: 9 of `test_secret_guard`, 5 of `test_try` and 1 of `test_si` fail, none with v; on Ubuntu none fails with either. The probe of guard-gaps, wordings of its trial (51206226010, Windows and macOS): the same answers in both arms.

After the fourth run only `INFOLDER` was changed, back to r's.

## The measurement was changed before the count

Written on 2026-12-22, before any counted seed was used. The limits and the median of the three seeds are as they were.

- **With the old way the times had held** in the first trial (run 51228316915, one seed): the most was 1.5 ms more on Windows for a short call, and on macOS 8.6% for a file elsewhere of 30 KB (13.9 and 15.1 ms). It was changed all the same, because experiments 254 and 260 failed by the same way of measuring, and this one could have by chance.
- **Why:** with r, v and a copy of r in turn, 126 times each on three machines with macOS (run 51234766043), **r against its own copy** differs by up to 0.8 ms for a short call (4 KB of notes; the limit is 1), v by up to 0.1 ms. With 31 pairs and three seeds r fails against itself in about 16 of 100 counts for 4 KB of French notes.
- **What is new:** r and v take turns as before, but the difference is taken inside each pair, and the median of these differences counts, not the difference of the two medians. A machine that is slow for a while slows both calls of a pair. 301 pairs for a short call and 101 for one of 30 KB, in place of 31.
- **Two controls with the new way** (run 51236586980, three seeds on each system, decided by `judge.py`'s own function): r against a copy of r holds in all 27 cases (9 calls, 3 systems) (at most 0.10 ms for a short call, 1.8% for those of 30 KB). r with a real delay inside the timed call fails in all 27 cases (9 calls, 3 systems). The delay is 2 ms, on Windows 7, where the limit is 5; for calls with a limit of 10% it is 15%.
- **The second trial** (run 51236373674, seeds 9131, 9132 and 9133): all five conditions hold. r stopped 51 to 54 of 78 on Windows with no language, v 77 and 78, as many as with A1. v less r, the most on Windows, Ubuntu and macOS: 0.05, 0.01 and 0.08 ms for a short call, 2.2, 0.2 and 0.2% for 30 KB. With r on Windows the 15 new checks fail, with v none on any system (run 51228316915).

## Counting

`probe.py`, per seed, with no language set and with C.UTF-8:
- 78 made-up secrets in 13 forms (written, by a command, saved already, as `\uXXXX`, in and behind a project's folder), each asked with a letter that holds A0 and with the one next to it, which holds A1. Five such pairs: Latin, Hebrew, two Chinese, emoji.
- 43 harmless calls with each of the five pairs.
- 18 cases of single functions in `sessions.sh`, `try.sh` and `own.sh`, each with "à" and "á".
- Real text: the 11 translations of git itself (its commit dec13ab6) with at least 50 lines that hold the byte, 12,030 lines, through `--scan`.
- The time of nine ordinary calls, 301 pairs each, 101 for those of 30 KB.

Seeds 9111, 9112 and 9113, which no trial used, on Windows Server 2025, Ubuntu 26.04 and macOS 15. The new checks run once with r on Windows and once with v on each of the three. The jobs are in `run.yml`; `judge.py` applies the conditions.

## What follows, fixed beforehand

**Released in 0.2.133** if all of these hold in every run:
1. guard, v: "stopped with A0" is the same as "stopped with A1", nothing is "missed with A0 alone", and v stops no fewer with A1 than r;
2. guard, v: "refused by v, not by r" is empty, and so is "by v only" for every file of real text;
3. helpers, v: no other answer with A0 for a case that begins with "sessions" or "try", and no other answer than r with A1;
4. on each system the median of the three seeds' differences, v less r, is at most 1 ms for each call under 30 KB (on Windows 5), and at most 10% for those of 30 KB;
5. the new checks fail with r on Windows and pass with v on all systems; the script checks pass; the count in the changelog is written with the release.

## What this cannot show

The secrets are made up. Only GitHub's Windows was measured. CredData was not run again: outside of Git Bash v differs from r only in how one pattern names its blanks.

## Result

Counted on 2026-12-22 and 2026-12-23 with the other changes of the version ([run](https://github.com/koenrohrer/self-improve/actions/runs/51245053330)), judged once with `judge.py`:

```
condition 1: yes, v stopped 77 to 78 of 78 with A0, as many as with A1; r on Windows with no language 50 to 53
condition 2: yes, 3870 harmless calls, 108270 lines of real text
condition 3: yes, 324 cases
condition 4: yes, most, v less r: windows-2025 +0.27 ms (short), windows-2025 +2.9% (long), ubuntu-26.04 +0.01 ms (short), ubuntu-26.04 +0.1% (long), macos-15 +0.09 ms (short), macos-15 +0.5% (long)
condition 5: yes, with r 15 new checks looked for, 0 others fail; 46 jobs of the checks workflow, 0 complaints
ALL HOLD
```

**released in 0.2.133**.
