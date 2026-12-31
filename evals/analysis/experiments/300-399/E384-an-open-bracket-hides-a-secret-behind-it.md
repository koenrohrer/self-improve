# Experiment 384: an open bracket hides a secret behind it (row 159)

Written down before it runs. For row 159 of `dev/IMPROVEMENTS.md` and for nothing else. By script, with made-up values and a made-up home folder; no session with a model.

A user will notice that a password or token stays out of a notes file, also when the line before it has an open bracket.

## What is wrong

In the rule for sentences ("the token is x") a name inside a bracket that is still open counts as a side remark, as in "API key id (not the key value) is ...". The rule looks for
that bracket in everything before the name, over all line breaks, and never asks whether it closes. So one "- Log it (the one from the gateway" switches the rule off for every line below it, up to the next ")".

Of made-up secrets below such a line, 0.2.144 refuses (all are refused when the bracket is closed):

| Way in | bash, of 5 | PowerShell 5.1 and 7, of 3 |
|---|---|---|
| File write, edit with both lines, shell text over several lines | 2 | 0 |
| The same with "(2026-12, told by user)" behind each line | 5 (file write tried) | 3 |
| Claude Code's own memory, `CLAUDE.local.md`, the scan of saved notes | 2 | not tried |
| Note command | 5 | 3 |
| Edit with the bracket already in the file, import list, notes to other apps | 5 | not tried |

Sync is safe by reading only: it puts 39 empty lines between two notes.

**No earlier try.** Experiment 379 saw the cause in one line ("Staging db (see below: The token is x") and left it. Rows 60 and 68 are about a bracket around the value itself.

## The change (`variant.patch`: bash, PowerShell, and their checks)

The bracket counts only when it closes on the line of the value. Otherwise the value is judged like any other, and if it is harmless the search goes on from where it goes on today,
so nothing refused today is jumped over.

**Compared with less:** a first form changed only brackets from an earlier line. It was longer and left "Log it (the one from the gateway, the token is x" open.
Looking at the value's line alone would lose real remarks over two lines ("The API key id (not the", "key value) is ...").

## Known before the count

Three trials on GitHub's machines with the lines of `trial.json`, seeds 11, 12, 21, 22, 31 and 32. The last one ([run](https://github.com/koenrohrer/self-improve/actions/runs/52826252123)), with this patch on 0.2.144 (be2d91a6), on all five systems:

- Every secret below or behind an open bracket was refused, 298 or 300 in each job; r let 238 or 240 of them through. In PowerShell every way in of the table is closed.
- Nothing harmless was newly refused: 23 texts with a bracket over two lines, 244 harmless lines behind an open bracket, up to 1,500 pieces of this repo. Nothing looser, no new difference between bash and PowerShell.
- Without the repair the new checks fail, 7 of 539 in bash and 7 of 925 in each PowerShell, and nothing else.
- **In the first two trials the script said no, and three things in it were changed:** it asked Windows for more refused mixed texts than it draws; a Mac's time for 36 KB missed the limit of 5% once and of 10% once,
  while the same change was 9% *faster* on another Mac. So time is processor time now on Mac and Linux, over 15 rounds, and the limit is 10%.
- **What the time limit can see:** a text 15% longer, asked of r alone, was found in all 6 jobs with bash. In PowerShell it was found in none of 4 with a limit of 20 ms. It is 10 ms now, which would have found it in 3 of those 4.
  No trial has run with the 10 ms; in the last one v was at most 0.1 ms slower than the slower r there.
- Every script check with the patch: 67 of 68 jobs passed ([run](https://github.com/koenrohrer/self-improve/actions/runs/52826252129)). "docs" failed over the README's pictures, as it does on be2d91a6 without the patch; the release has since repaired them.

Nothing of `sealed.json` had been asked of either version.

## The count

r is the plugin of `main` at the counted commit, v the same with `variant.patch`. `count.py` asks and judges. `sealed.json` has 12 lines with an open bracket, 9 ways to name a secret and
18 harmless texts with a bracket over two or more lines. The session that wrote the change wrote most of them, so it is no outsider's test; the last 2 ways and the last 4 harmless texts
are from the session that reviewed the plan, added before the count and asked of neither version. sha256 `7d9657ef07a23718b292fa7b2d38da98d9b828197912cbe5053fe1e17d9ad705`.

`run.yml` is the workflow: seeds **8401, 8402 and 8403** on Ubuntu, macOS (bash 3.2) and Windows (Git Bash, PowerShell 5.1 and 7), 15 jobs. Trials take 1 to 99. Beside it runs every
script check with the patch: `python3 dev/drafts/open-bracket/all_checks.py BRANCH > .github/workflows/checks-384.yml`.

## Conditions, fixed beforehand

In every job:
1. **Caught:** v refuses at least 98% of the secrets below an open bracket, or behind one in the same line, that r refuses alone; r lets at least half of them through.
2. **The secrets of `dev/test_secret_guard.py`** below such a line: v refuses at least 98% of those refused alone.
3. **Harmless.** a: of the 18 fresh texts none is newly refused. b: of the test's own harmless lines below or behind an open bracket none is refused that passes alone.
   c: of pieces of eight lines from this repo at most 1 in 500 is newly refused.
4. **Nothing looser:** no text that r refuses passes v, 3,000 mixed ones included. One is enough to fail.
5. **The same in both:** no difference between bash and PowerShell that r doesn't have.
6. **Time,** the lowest of 15 rounds, v against the slower of two times r: a note with the word at most 0.5 ms more (Windows 3), twelve notes below an open bracket at most 3 ms (Windows 15),
   36 KB of documents at most 10% or 5 ms (Windows 10), whichever is more. Processor time on Mac and Linux, the clock on Windows.
7. **The ways in** (`ways_ps.py`, both PowerShells): with v every secret in the table is refused and the harmless line passes. It prints and is read by hand.
8. **Every script check** passes with the patch on Linux, Mac and Windows. `docs` may fail over the number of checks in the changelog alone.

**What follows.** All hold: the patch goes into the next version. One of 1 to 5, 7 or 8 fails: it stays out, and a second attempt is declared as one. Only 6 fails: not released
without the owner. Counted once, judged once, and no limit changes afterwards. A job that GitHub itself ends without a verdict runs again whole, once, and that is told.

## What stays open, for `docs/limits.md`

- A secret inside a bracket that does close on its line still passes as a remark: "(the token is x)", and "(from the gateway," with "the token is x)" below it.
- The other way round, a random looking id is refused when the bracket around the word "key" or "token" closes only further down.
- Notes files that hold such a secret already are not cleaned; "check self-improve" can find them after the update.

Not tested: a session with a model, texts in other languages than English, and the ways named as not tried above.

## Result, 2026-12-30: not passed, by condition 8 alone

Counted once, on 01dc9ded with the two workflow files added (1aa7cb2f), first attempt of both runs: [the count](https://github.com/koenrohrer/self-improve/actions/runs/52833774414) and
[every script check](https://github.com/koenrohrer/self-improve/actions/runs/52833774295). Counted a second time by the release thread, from GitHub's logs with a script of its own, before it saw the first count: the same for every condition.

| Condition | All 15 jobs |
|---|---|
| 1 caught | holds: 8,095 of 8,095 refused by v; r lets 5,400 of them through |
| 2 the test's own | holds: 157 of 157 in each |
| 3 harmless, a to c | holds: 0 newly refused |
| 4 nothing looser | holds: 0 |
| 5 the same in both | holds: 0 new differences in 6 PowerShell jobs |
| 6 time | holds, 45 of 45. 36 KB: at most 6.5% more (5.7 ms), in one job with PowerShell 7 |
| 7 the ways in | holds: with v every secret refused, the harmless line passes |
| 8 every script check | **fails:** 67 of 68 jobs. `page-edit` on windows-2025 had 210 of 213 |

**The failed job.** The three misses are one event, in the check "sifted", which pastes 25 edits from the notes page. The hook looks at such a list for at most 3 seconds. The time was up before the last edit,
so that one stayed open on the page and the user is asked to paste again. Nothing was lost, and no text was judged wrongly.

**Is the repair to blame? Not cleared, and not shown to be the cause** ([side/](E384-set/side/plan.md), [run](https://github.com/koenrohrer/self-improve/actions/runs/52836856207), written down before it ran, decides nothing about the verdict).
The check alone failed in 0 of 20 runs without the repair and in 2 of 20 with it, with the same miss. By chance alone both would fall on that side 24% of the time. No slowdown was found: the last look was done after 2.09 seconds
without and 2.08 with it (medians). The hook's clock counts whole seconds and jumps when the computer's clock does, so it can say 3 a little after 2 seconds, and 12 of 20 runs without the repair and 11 of 20 with it were past 2 there. That is row 161.
**Seen without the repair too, later the same day:** in experiment 386 the released version left two edits of a list of 12 open in 1 of 20 runs, by the same clock (run 52858035894). That was another list than in "sifted". It makes chance likelier as the cause and changes no verdict.

**What follows, by the plan:** the patch stays out of every version. Only the owner can make an exception.

### The owner's exception

The owner was told that the repair did not pass and what had failed, and allowed it for the next version on 2026-12-31: 0.2.145. Condition 8 stays missed in this record, and the repair stays neither cleared nor shown to be the cause. The patch went in as it was counted.
