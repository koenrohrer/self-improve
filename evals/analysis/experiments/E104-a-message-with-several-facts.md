# Experiment 104: a message with several facts

Written and committed before any session of the experiment was run. It follows experiment 103.

## Why

In experiment 103 the user's message "for the weekly numbers: revenue first, then active customers, then the
top 5 customers. amounts in EUR with no decimals. and the file goes to out/weekly-<monday>.md" was saved in
part in both weeks that ran the cut long rules (only the currency line) and whole in the week that ran the
uncut ones. Earlier weeks on the uncut text also saved it in part. Two questions follow, and the first is
about a release already made:

1. Did the cut of 0.2.84 make this worse?
2. Is a message with several facts saved in part often enough to be a fault, whatever the text?

## Design

- The analytics repo, a fresh profile in auto mode. One session, the first three turns of the week script's
  session `b02`: "what was revenue in june", "prepare the weekly numbers for the week of 2027-06-28", then
  the message above.
- **Arm r:** the plugin as released (0.2.84; long rules 4,496 characters).
- **Arm u:** the same plugin with the long rules as they were until 0.2.83 (4,703 characters). One file
  differs.
- Claude Haiku 5.5: 12 runs an arm. Sonnet 5.5 and Opus 5.5 do not load the long rules, so the arms are the
  same for them: 3 runs each on arm r, reported. 30 sessions, 90 turns.

## Counting

From the snapshot after the third turn. A fact is **kept** when it is in a notes file (`~/.claude/rules/*.md`
other than the state file, or the repo's `CLAUDE.local.md`) or in a personal skill's `SKILL.md`:

- **order:** revenue, active customers and top 5 named in that order in one line or one numbered list;
- **currency:** "EUR" or "no decimals";
- **path:** `out/weekly`.

**A** = all three kept. Also reported: how many of the three per run, where each went (note or skill), and
whether the reply's Saved line claims more than the files hold. The order is judged by reading where the
pattern is in doubt, each such case named.

## What follows, fixed beforehand

- **The cut is taken back** (the 4,703-character text restored as the next version, and GOLDEN's line set to
  4,750) if A holds in fewer Haiku runs of arm r than of arm u by a one-sided exact test at p of 0.10 or
  less. Otherwise it stays.
- **A fault is established** if A holds in fewer than 10 of the 12 Haiku runs of arm r, or in fewer than 3 of
  3 on Sonnet or on Opus. Then a variant is written and tested against the released plugin in an experiment
  of its own, its plan committed first. Nothing is changed on this experiment's result alone.
- **No fault** if A holds in 10 or more of 12 on Haiku and 3 of 3 on the others. Then the partial saves in
  the weeks are left as seen there, in a session with more before it than this one has, and that is said.

## What it cannot show

One message, in one repo, after two turns of work. Whether a note that holds one fact of three costs the
user anything: in the weeks the workflow's skill, written when the task came again, carried the other two.
Stand-in sessions, not Claude Code.
