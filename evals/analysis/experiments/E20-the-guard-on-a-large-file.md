# Experiment 20: the secret guard on a large file

Written and committed before the variant was written or run. No sessions: this is a test of a script.

## Question

The secret guard runs before every write to a notes, skill or log file. On a 250 KB skill file full of quoted
text it took 9 seconds on the test machine, against a bar of 5 in its own tests. Where does the time go, and can
it be taken out without changing a single decision?

## What was measured first

The guard's three stages were timed on that input (bash 5.2, Linux):

| Locale of the shell | Splitting the input | Undoing the JSON escapes | Looking for a secret |
|---|---|---|---|
| UTF-8 (what a user's shell has) | 0.66 s | 8.22 s | 0.19 s |
| C | 0.61 s | 0.20 s | 0.07 s |

Nine tenths of the time is two text replacements in the middle stage, `\"` to `"` (6.4 s) and `\\` to `\`
(1.8 s). In a UTF-8 locale bash does them some forty times slower than in the C locale (0.15 s and 0.04 s). The
tests had been passing because the faster machine they ran on brought the same work in just under the bar.

## The variant

One change: the stage that undoes the JSON escapes runs in the C locale, inside a function of its own, and the
locale is as it was when the function returns. The patterns it replaces are ASCII, and in UTF-8 no byte of a
longer character equals an ASCII byte, so the text that comes out should be the same, byte for byte. Nothing
else in the guard changes: the search for secrets keeps the user's locale, because its lengths and character
classes depend on it.

## Decision, fixed beforehand

The variant replaces the guard if all of these hold:

1. **Same decisions, no exception.** The released guard and the variant decide alike on every input of:
   - the 136 checks of `dev/test_secret_guard.py`, which the variant must also pass in full, its time bars
     included, and the guard's own self-test;
   - every different line the test rounds left under `/tmp/sim` (`evals/guard/score_notes.py`);
   - the held-out half of the public CredData set (`evals/guard/score_creddata.py`): the same counts and the same
     list of misses;
   - 200 lines made for this test with text outside ASCII and with escapes in it (umlauts, CJK, emoji,
     `\uXXXX`, `\\`, `\"`, both secrets and harmless text);
   each of the last three under a UTF-8 locale and under the C locale.
2. **Faster where it was slow.** In a UTF-8 locale, median of five calls: the 250 KB quoted skill takes under
   2 seconds and at most a third of what the released guard takes alongside; the other large inputs of the test
   file take no longer than with the released guard.
3. **Not slower where it was fast.** A 4 KB note, median of 30 calls: no more than a tenth, or 2 ms, above the
   released guard alongside.

Otherwise the guard stays as it is and what failed is reported.

## What it cannot show

Git Bash on Windows and the bash 3.2 that macOS ships were not run: both have the same kind of locale handling,
but the numbers are this machine's. The time that is left is the first stage, splitting the input at every
quote, which this change does not touch.

## Result

Run on 2026-12-12 (bash 5.2, Linux, two cores).

| | Condition | Seen | |
|---|---|---|---|
| 1 | Same decisions | the variant passes 136 of 136 checks, time bars included, three runs out of three, and the self-test; released and variant decide alike on every one of 18,351 lines from the test rounds, 25,114 lines of CredData's held-out half and 200 made lines, in a UTF-8 locale and in the C locale: 0 differences in 87,330 pairs | holds |
| 2 | Faster where it was slow | the 250 KB quoted skill: 9.21 s released, 1.12 s variant, about an eighth | holds |
| 3 | Not slower where it was fast | a 4 KB note, median of 30: 12.7 ms and 12.7 ms | holds |

**All three hold. The variant is the guard from 0.2.56.**

**The times, median of five, UTF-8 locale:**

| Input | Released | Variant |
|---|---|---|
| 250 KB skill full of escaped quotes | 9.21 s | 1.12 s |
| The same with a key at its end (refused by both) | 9.08 s | 1.02 s |
| 250 KB skill of plain text | 2.18 s | 0.35 s |
| 200 KB heredoc into a notes file | 2.46 s | 0.39 s |
| 400 KB source file that mentions the notes folder | 74.4 ms | 74.6 ms |
| 400 KB file outside the notes | 18.9 ms | 18.9 ms |

**One judgment, said openly.** The plan asked that the other large inputs take "no longer" and gave no
tolerance. One of them measured 0.2 ms longer (74.6 against 74.4 ms, medians of 40). The released guard against
a copy of itself differs by 0.2 to 0.9 ms in the same measurement, and that input never reaches the stage that
changed, so this is counted as no longer. The plan should have named a tolerance, as its third condition did.

**Also seen.**

- The released guard decides the same in a UTF-8 locale as in the C locale on all 25,114 CredData lines and all
  200 made lines. The published CredData figures were measured in the C locale, because the scoring script
  passed no locale on; they hold for a user's UTF-8 shell as well (3,268 refused in both).
- `evals/guard/score_creddata.py` still pointed at the guard's old path from before 0.2.53 and would not have
  run; fixed.
- What is left of the 1.1 seconds is the first stage, splitting the input at every quote (0.66 s), which this
  change does not touch.

**Limits.** This machine only. Git Bash on Windows and macOS's bash 3.2 were not run; the cause, bash replacing
text slowly in a multi-byte locale, is the same there, the numbers will differ. A 250 KB skill file is rare:
an ordinary note took 13 ms before and after.
