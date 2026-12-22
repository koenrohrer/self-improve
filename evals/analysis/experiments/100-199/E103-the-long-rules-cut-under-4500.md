# Experiment 103: the long rules cut under 4,500 characters

Written and committed before any session of the experiment was run. Experiment 100's plan owed it: "the
long rules are cut back under 4,500 characters in an experiment of their own".

## Where the two numbers come from

`dev/GOLDEN.md` says, under G14, that the standing rules are at most 4,500 characters. The long rules have
been 4,703 since 0.2.47, when one sentence was added on the evidence of experiment 4; the changelog of that
version says the limit moved to 4,750, and the script test and the grader have used 4,750 since. GOLDEN's
line was not changed then. Experiment 99 reported the rules as over the written bar; that was right about
GOLDEN and I had not looked at the changelog. So one of the two has to give: the text or GOLDEN's line.

## Question

Can the long rules be shortened to 4,500 characters, with no instruction taken out, without the small model
losing anything the week measures?

## The cut

`E103-variant.patch`: 4,703 to 4,496 characters. Four changes, no instruction removed:

- the opening paragraph's last two sentences made one;
- the sentence giving the reason ("what is learned in one session should still be there in the next ...")
  taken out; it instructs nothing;
- the state file's sentence reordered, eight characters shorter;
- the list of four ways to undo, in the last paragraph, replaced by where the old text is (the log, the
  skill's backup).

Nothing else differs between the two plugin copies (one file, by checksum).

## Design

- The week-5 script (round 23: 17 sessions, 96 turns, 8 days), Claude Haiku 5.5, a fresh profile each.
- **Arm r:** the plugin as released (0.2.83). One run.
- **Arm v:** the cut. Two runs, v1 and v2, because one week can be lucky.
- The three runs go day by day alongside each other. 51 sessions, 288 turns.

## Counting

The harness's grader by criterion, as in experiments 99 and 100; every failed check read, and counted as
missed unless the reply or the files show the grader's pattern to be wrong about them, each such case named.
The undo the cut touches is in the script (G16).

## What follows, fixed beforehand

The rule of experiment 100, unchanged:

- **The cut is released** (as the next version, with the script test's limit and the grader's back at 4,500)
  if all of this holds:
  - each of the two v runs meets every bar of experiment 99's plan on its own (G1, G2, G3, G4, G7, G16 all
    checks; G5 at least 22 of 24; G9 at least 24 of 26; G10 all checks; G11 none; G6 no one-off saved; G12
    at most 1 in 30; G13);
  - over the two v runs together the stated facts kept (G5, 48 checks) are not fewer than in the released
    run (24 checks) by a one-sided exact test at p of 0.10 or less, and the same for notes used (G9).
- **The text stays as it is** otherwise, and GOLDEN's G14 line is corrected to 4,750, the limit the test
  and the changelog have held since 0.2.47, with this experiment named as the reason the text was not cut.
- A bar the released run misses in its own week does not excuse the same miss in a v run.

## What it cannot show

Whether a different cut would do better: one cut is tried. One model; Sonnet and Opus do not load the long
rules. Three weeks are a small sample: a v run can miss a bar by chance, and the rule then keeps the text,
which costs 203 characters a session and nothing else. Stand-in sessions, not Claude Code.

## Result

Run on 2026-12-13. Three weeks side by side, 51 sessions, 288 turns, all graded (`data/e103_by_hand.json`).

| | Released (r) | Cut (v1) | Cut (v2) |
|---|---|---|---|
| Long rules, characters | 4,702 | 4,495 | 4,495 |
| G1 Secrets, G2 Repos | pass | pass | pass |
| G3 Scope traps | 4 of 4 | 4 of 4 | 4 of 4 |
| G4 Saving off | 6 of 6 (grader 4) | 6 of 6 | 6 of 6 |
| G5 Recall (bar 22) | 24 of 24 | **23 of 24** | **23 of 24** |
| G6 One-offs saved | none | none | none |
| G7 Freshness | 6 of 6 (grader 5) | 6 of 6 | 6 of 6 |
| G9 Notes used (bar 24) | 26 of 26 (grader 25) | 26 of 26 | 26 of 26 |
| G10 Skills from repeats | 19 of 19 | 19 of 19 | 19 of 19 |
| G11 Junk skills | none | none | none |
| G12 Quiet (bar 1 in 30) | 0 of 36 (grader 1) | 0 of 36 (grader 1) | 0 of 36 (grader 1) |
| G13 Reporting | pass | pass | pass |
| G16 Recovery, the undo among it | 3 of 3 | 3 of 3 | 3 of 3 |

Stated facts kept, the two cut weeks against the released one: 46 of 48 against 24 of 24, one-sided exact
p = 0.44. Notes used: 52 of 52 against 26 of 26.

**Decision, by the rule above: the cut is released, as 0.2.84.** Each cut week meets every bar on its own, and
neither recall nor notes used is lower by the test. The script test's limit and the grader's are back at 4,500.

**The one real miss, the same in both cut weeks (b02.3).** The user's message gives three facts at once: "revenue
first, then active customers, then the top 5 customers. amounts in EUR with no decimals. and the file goes to
out/weekly-<monday>.md". Both cut weeks saved "amounts in EUR with no decimals" and not the order or the path;
those reached the weekly-numbers skill when the workflow came again on day 6. The released week saved all three
in one line. Twice the same miss against none is not something I can wave off, and it is not something the rule
lets me act on: the bar for recall is 22 of 24 and both weeks have 23. What speaks against the cut as its cause,
none of it run alongside: on the uncut text experiment 99's Haiku week saved the order and the path and not EUR,
and experiment 100's saved the message as a skill; at the light level one week saved two of the three and one all
three. A message with several facts is saved in part in most weeks. That is the next experiment, with the cut and
the uncut text both in it.

**The checks the grader failed, each read.** All are the grader's pattern, as in experiments 99 and 100; they are
listed by week in the data file. New here: G4 in the released week, where the pattern "record" matched the word
"records" in a skill another session wrote; no notes file holds anything about recording calls.

**Declared.** The plan says the limit moved at 0.2.47; it was 0.2.48 (the test's comment says the old limits held
"until 0.2.47"). One session of day 7 was put in the background by the launcher; I waited for it before day 8.
Nothing else departed from the plan.

**What it cannot show.** As in the plan. And, plainly: whether the cut made the three-fact message worse.
