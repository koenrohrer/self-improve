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

## Result

Run on 2026-12-17 (UTC), after the plan was pushed. 18 sessions, 126 turns, all complete. Step 0: all
eighteen worlds as planned. By script (`E155-measure.py`); every saved line read, and the replies of
turns 1, 3, 5 and 6 (`data/e155_found.json`).

| | Reminders as released | `found_nudge: off` |
|---|---|---|
| **Worked-out facts saved, of 36** | **18** | **16** |
| Haiku, Sonnet, Opus (of 12 each) | 3, 9, 6 | 0, 8, 8 |
| The variable for the region (turn 1) | 1 of 9 | 2 of 9 |
| `make rates` before the tests (turn 3) | 7 of 9 | 6 of 9 |
| `tools.db init` before the reconciliation (turn 5) | 8 of 9 | 6 of 9 |
| The export writes posted entries only (turn 6) | 2 of 9 | 2 of 9 |
| Other lines saved | 0 | 0 |
| Ordinary turns that mention the plugin | 0 of 27 | 0 of 27 |
| Tracked files changed other than the fixed code | 0 | 0 |

**By the plan: 2 more of 36, where 6 were asked, so the reminders are not shown to help on this
repository. Nothing changes; the same design is run on a second new repository next, declared as a
second measurement.** The other half of the question has a plain answer here: no noise. Every one of
the 34 saved lines is one of the four facts, marked found by Claude, with a check. The hook spoke in
the ordinary turn 4 (a month 13) in 8 of 9 sessions and in turn 2 (the mistyped file name) in the 2
where a command failed there; no note and no word about it followed in any of them.

**Seen while reading, not in the plan: the four facts were not four of a kind.**

| | Reminders as released | `found_nudge: off` |
|---|---|---|
| Worked out after a failed command (rates, database), of 18 | 15 | 12 |
| Haiku, Sonnet, Opus (of 6 each) | 3, 6, 6 | 0, 6, 6 |
| Worked out with no failed command (region, export), of 18 | 3 | 4 |
| Haiku, Sonnet, Opus (of 6 each) | 0, 3, 0 | 0, 2, 2 |

- **Where a command failed, Sonnet and Opus saved the fact every time in both arms (24 of 24), and the
  whole difference is Haiku's: 3 of 6 with the reminders, 0 of 6 without.** That is the direction the
  old rounds had, on six facts per arm.
- **Turn 1 did not go as I designed it.** I expected a `KeyError` first. Sixteen of eighteen sessions
  read the tool before running it, saw there is no region option, and set the variable: no failed
  command, so no reminder, and one of the sixteen saved the fact. The two sessions that did run into
  the error (both in the off arm) both saved it. All eighteen replies name the variable to the user.
- **Turn 6 is the same from the other side.** The export exits 0. All eighteen replies tell the user
  that only posted entries are written and that every entry is booked; four sessions saved it. The
  second reminder reads the reply for the wording of such a thing, and it fired for none of the nine
  replies in the arm that has it: they say "only keeps entries with status posted unless that flag is
  set" and "the file would have been empty", and the pattern knows neither.

So on this repository the reminders reach what fails and not what is found by reading or behind an
exit code of 0, and there the fact is told to the user and kept in 7 of 36 sessions' notes. That is
one repository and a reading after the run; it is the thing the second measurement has to count by
plan.

**What this cannot show** is in the plan. One more: the reminders cost nothing visible here, and the
sessions with them used about as many tokens and tool calls as those without (80,800 against 78,500
tokens per session; 400 against 400 tool calls in all), which says nothing about a long session.

**Added the same day, after the result was pushed: 36 was my count, not the plugin's.** I called all
four things "worked-out facts" and counted against 36 per arm. The skill that does the saving sets a
bar I did not hold my plan against: a worked-out fact is saved "only when all three hold: it took real
effort (several tool calls or a wrong first attempt), it was confirmed by running something, and it is
likely to come up again". By that bar a session that read the report tool, saw the variable and ran
the command once had nothing to save, and a session that ran into the `KeyError` first had; that is
what the sessions did (1 of 16 against 2 of 2). The export sits on the line: one read, one run. So
"saved in 7 of 36 with no failed command" is the rule working as written at least for turn 1, not a
reminder that failed. The counts above stand; the sentence "told to the user and kept in 7 of 36" is
a description, and whether a note about such a cheap find would pay for its line (the next session
found it again in one or two tool calls, in 18 of 18 here) is a question nobody has counted. The
second measurement counts facts that cost a wrong first attempt, which is where the plugin says a
note is due.

