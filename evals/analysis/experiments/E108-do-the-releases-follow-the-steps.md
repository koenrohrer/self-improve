# Experiment 108: do the releases follow the release steps?

Written and committed before the audit was run on the history. No sessions.

## Why

The owner asked for the steps every release follows (`dev/RELEASING.md`, written today from what has been
done so far) and noted that whether they are followed is itself something to find out, not to assume. The
list was written by the one who made the releases, so "we already do this" is exactly the kind of belief
the method exists to test.

## Question

Of the steps a git history can show, how many did each past release follow, and do the four releases of
today (0.2.83 to 0.2.86) follow all of them?

## Design

`dev/release_audit.py`, committed with this plan and not yet run on the history (it was compiled only).
It reads every commit whose subject starts with a version and checks:

- **version** (step 12): manifest and every skill at the subject's version, one above the release before;
- **docs** (step 13): changelog and README in the same commit; for a release that names an experiment,
  also the one-line record, the results data and the evals page;
- **plan** (step 5): each named experiment's plan first committed earlier, in its own commit, without a
  result in it;
- **patch** (steps 4 and 10): each named experiment has a variant patch committed before the release;
- **commit** (step 16): both trailer lines;
- across the history: no commit outside a release changes `plugin/`.

Two runs: the whole history, and `--since 0.2.47`, the version at which experiments began.

## Counting

The script's tallies and its list of breaches, as printed. Each breach in the releases since 0.2.79 (this
session's and the one before) is read against the commit, and the script is corrected where it is wrong
about one, each such case named.

## What follows, fixed beforehand

- **A breach in 0.2.83 to 0.2.86** is said plainly, with its cause, and the step or the script is mended so
  that the audit stops the next such push. Nothing already pushed is rewritten.
- **Breaches in older releases** are recorded as history: the steps were not written down then. They are
  counted and summed up by kind, not listed one by one in the README.
- **A step that the history shows was often broken** (in more than one release in five since 0.2.47) and
  that the script can check becomes a gate: the audit runs before every push, beside `dev/test_docs.py`.
- Nothing under `plugin/` changes on this experiment. No version.

## What it cannot show

Steps the history does not hold: whether misses were read, whether the rule was followed in spirit, whether
the hygiene checks of step 15 were made. Whether the plan was committed before the sessions ran: the
history shows the order of commits, not of work. The audit and the list have the same author.

## Result

Run on 2026-12-13, on the history up to 0.2.86. No sessions (`data/e108_by_hand.json`).

| Step the history can show | Since 0.2.47 (40 releases) | Whole history (79) |
|---|---|---|
| **version**: manifest and skills at the version, one above the last | 40 of 40 | 79 of 79 |
| **docs**: changelog, README and the record in the same commit | 38 of 40 | 62 of 79 |
| **plan**: each named experiment's plan committed earlier, without a result | 39 of 39 | 39 of 39 |
| **patch**: a variant patch committed before the release | 32 of 39 | 32 of 39 |
| **commit**: both trailer lines | 40 of 40 | 79 of 79 |
| commits that changed `plugin/` without being a release | 0 | 0 |

One release since 0.2.47 names no experiment anywhere: 0.2.53, "an install copies the plugin only". The plan and
patch steps are not counted for it.

**Today's four releases (0.2.83 to 0.2.86) follow every step the history shows.** So does every release since
0.2.72.

**What was not followed, by kind.**

- **The patch, 7 of 39:** 0.2.47 to 0.2.51, 0.2.56 and 0.2.71. In those the variant was described in the plan and
  built in a copy, and no patch file was kept. The plan came first in all 39, so the rule was fixed in time; what
  the history cannot prove for those seven is that what shipped is byte for byte what was tested.
- **The docs, twice since 0.2.47.** 0.2.47 left the one-line record out of its commit, and 0.2.71 the evals page.
  Before 0.2.47, 15 of 39 releases went out without the changelog or the README in the same commit.

**What follows, by the rule above.**

- No breach in 0.2.83 to 0.2.86: nothing to mend there.
- No step was broken in more than one release in five since 0.2.47 (the patch: 7 of 39), so the rule does not
  make any of them a gate. The audit is put before every push all the same, in step 14 of `dev/RELEASING.md`:
  the owner asked that the steps always be followed, it costs a second, and it fails when the newest release
  breaks one. That goes further than the rule asked, in the direction of more checking, and is said here.
- Older breaches stay as history. Nothing is rewritten.

**Declared: the script was wrong twice before it was right.** First it took the experiments of a release from
the commit's subject only; 29 of 40 subjects name none, so it checked 11 releases and reported "11 of 11". Then
it read the changelog entry too, with a pattern that lost a number followed by a comma ("experiment 31, plan
committed first"), skipped eight releases and reported "31 of 31" and "19 of 31". I had written those numbers
into the result before checking one claim in it against the history; that check is what showed the second
fault. After the result was pushed I tied the corrected script to named releases once more and found a third,
harmless fault: it read "Experiment 102, 64 sessions" as also naming experiment 6. No count changes (those
early plans are older than every release), and the pattern is mended. All three sets of numbers are in the data file. The lesson is the one experiment 101 already taught: a
count that looks clean has to be tied to a case by hand before it is written down.

**What it cannot show.** As in the plan. In short: the history shows that the plans came first and the docs went
along. It does not show that I read what I said I read.
