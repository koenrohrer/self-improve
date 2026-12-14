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
