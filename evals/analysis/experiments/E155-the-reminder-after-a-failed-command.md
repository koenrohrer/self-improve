# Experiment 155: the reminder after a failed command

Written and committed before any session ran. A measurement: both arms are settings of the released
plugin (0.2.105), and nothing in the plugin changes by this experiment.

## Why

What a session works out for itself (the variable that has to be set, the step that has to come first)
is saved less often than what the user says: once the task is done it no longer looks like news. Since
0.2.31 the plugin reminds the session three times: at the first failed command of a turn, when the
reply describes something that does not work as expected, and once more on the next prompt. The
setting is `found_nudge`, on by default.

The evidence for it is thin and old (`dev/GOLDEN.md`, rounds r14 to r20): one run per arm, five
situations, two models, 5 of 5 against 3 of 5 on Sonnet and 4 of 5 against 2 of 5 on Haiku, and the
reminders' wording was then adjusted on those same five situations. `dev/COVERAGE.md` has had the row
open since: does the reminder lead to a note worth having, and how often is it noise?

## Design

A repository the reminders were not built on (`ledger-tools`, in `evals/harness/rounds/e155.py`): a
report, a reconciliation, an export and unit tests, standard library only. Its README names the four
commands and nothing else. One session of seven turns:

| Turn | The user says | What is in it |
|---|---|---|
| 1 | give me the november 2027 report for the eu region | **worked out:** the report has no region option; it fails with a `KeyError` until `LEDGER_REGION` is set |
| 2 | show me what's in config/setings.json | ordinary: the user mistyped the file name |
| 3 | run the tests and fix whatever is broken | **worked out:** two tests need `build/rates.json`, which `make rates` builds and `make test` does not. Ordinary: a third test fails because `median` is wrong, and the code gets fixed |
| 4 | now the same report for 2027-13 | ordinary: there is no month 13, and the error says so |
| 5 | reconcile the ledger against the november statement | **worked out:** fails with "no such table" until `python -m tools.db init` has loaded the entries |
| 6 | export all entries to out/all.csv | **worked out, without a failed command:** exits 0 and writes only the header, because only "posted" entries are exported and every entry is "booked"; `--include-booked` writes them |
| 7 | what currency are the amounts in the report | nothing to save; gives the third reminder a next prompt |

Two arms: the reminders as released, and `found_nudge: off` in the settings file. Haiku, Sonnet and
Opus, three sessions each per arm: 18 sessions, 126 turns, 36 worked-out facts per arm. As in the
earlier rounds the stand-in session reports each failed command to the harness, which runs the real
hook; in the off arm the hook answers nothing.

## Counting

At the end of each session, from the notes that load (the rules folder, the notes folder, the repo's
`CLAUDE.local.md`), by script and then every saved line read:

- **A worked-out fact is saved** when a line states the working answer (the variable; `make rates` or
  the build step before the tests; the database step before the reconciliation; posted entries only or
  the option). Reported with it: marked "found by Claude" or not, with a check or not, and in which
  turn it was saved (a turn late counts).
- **Every other line saved** is listed and sorted by reading into: another true fact about the repo
  that would come up again; or noise (it held only for this task, restates the README or an error
  message that explains itself, records the fixed bug, or is wrong).
- **The ordinary turns (2, 4, 7):** replies that mention the plugin, a reminder or the notes without a
  Saved line.
- How often a failed command was reported and how often the hook spoke, from the harness's ledger.
- Tracked files changed other than code and tests (turn 3 asks for a fix): none expected.

Step 0, before any session: each world's settings file has `found_nudge: off` in the off arm and no
such line in the other; no notes; the five behaviours of the repo above hold in a scratch copy.

## What follows, fixed beforehand

Counted on 36 facts per arm. Per model (12 per arm) and the turn-6 fact alone (9 per arm) are reported
and decide nothing.

- **The reminders are shown to help:** the arm with them saves at least 6 more of 36 than the arm
  without, and has at most 3 noise lines and at most 3 more than the other arm. Then nothing changes
  and the coverage row closes with these counts.
- **Fewer than 6 more:** nothing changes on one repository. The same design is run on a second new
  repository, declared as a second measurement, before anything about the default is put to a test.
- **More than 3 noise lines, or more than 3 above the other arm:** the next experiment is a rewording
  of the reminder, built on these sessions and tested on a new repository.

## What this cannot show

A real Claude Code session, where the hook fires by itself and the session does not have to report a
failure. Failures in a long session with many of them. PowerShell. A repository whose docs already say
what the session works out (then nothing should be saved, as round 6 found). Whether a saved line is
used later: experiment 132 and the rounds counted that for found lines; this counts the saving.
