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
