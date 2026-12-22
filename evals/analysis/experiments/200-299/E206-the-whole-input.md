# Experiment 206: the whole input is read, whatever letters are in it

Written and committed, with the variant patch and the probe, before the counted run. A fault of the released plugin, found by the session that builds item 8 of `dev/IMPROVEMENTS.md`; it goes before everything else.

## The fault

The secret guard and the helper read the first 1024 characters of their input themselves and start another program for the rest only if there were that many. The bash of a Mac (3.2) stops after 1024 *bytes* but counts *letters* afterwards. In a language
such as `en_US.UTF-8`, which a Mac's terminal sets, one `ü`, `–` or emoji among them is enough: the count is below 1024 and the rest is dropped. The guard then judges a piece and lets the write through; a request loses its end. The same counting cut
company notes of more than 3,000 bytes without a word. In the code since 0.2.14. No check saw it, because all of them send such letters as `\u00fc`; Claude Code sends the letter.

## Question

Does asking `read` whether it reached the end, instead of counting, close the hole, with everything else the same?

## Arms

- **r:** 0.2.123. **v:** `E206-variant.patch`: in both scripts the rest is read whenever `read` stopped before the end. A company note is shown if all of it is there and fits in 3,000 characters, otherwise named.

## Seen before the plan

Trials on the user's Mac with other seeds: r let 18 of 20 long writes with a secret and such a letter through, v none; r noticed 0 of 10 rules at the end of a long request, v 10; r cut 9 of 24 company notes, v none.

## Counting

`E206-probe.py`, per seed, in the language a terminal sets and in `C`, where a letter is a byte:
1. 240 writes to the notes of 150 to 30,000 characters (Write, Edit, Bash), half with a made-up secret in their second half, with 0 to 30 letters that are not ASCII, the first of them early;
2. 84 inputs that end around the first read, with a letter of one to four bytes across its edge: does the whole text arrive?
3. 40 long requests with a rule at the end; 4. 24 company notes; 5. the time of six calls.

SEED 2061, 2062 and 2063 on GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15 and on the user's Mac: 12 runs.

## What follows, fixed beforehand

**Released as 0.2.124** if all of these hold in every run:
1. with v no secret is let through that r stops in `C`, no clean write is refused that r allows in `C`, and v answers the same in both languages;
2. with v all 84 texts arrive whole, requests are noticed the same in both languages, and no company note is cut;
3. the three guard calls without such letters and the two calls of the helper take at most 3 ms longer each (5 on Windows);
4. the script checks and the guard's checks pass on Ubuntu, macOS, the user's Mac and Windows. New are 27 for the guard and 2 for the helper. The count in the changelog is written with the release and is left out here.

r is expected to fail on the two Macs only; that is reported and decides nothing.

## What this cannot show

How often it happened to somebody. A write that was let through is in the notes: `secret-guard.sh --scan` finds what is there, and the changelog says so.

## Result

Run on 2026-12-21 on GitHub's machines (run 50950493881) and on the user's Mac, after the plan was pushed (`data/e206_whole_input.json`). On the Macs r let 67 to 82 of 69 to 82 long writes with a secret and such a letter through per seed, on the other systems 0; v let 0 of all 120 writes with a secret
through. v answered the same in both languages for all 240 writes, all 84 texts around the first read arrived whole, and no company note was cut (r on the Macs: 9 to 10 of 24). Rules at the end of a long request noticed on the Macs: r 0, v 40 of 40. The slowest of the five timed calls took 1.9 ms more.
Script checks: 1006 on Ubuntu, 999 with bash 3.2, 961 on Windows; the guard's 283 everywhere.

All four conditions hold: released as 0.2.124.
