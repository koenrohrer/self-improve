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
