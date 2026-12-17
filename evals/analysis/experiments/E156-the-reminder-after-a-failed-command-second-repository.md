# Experiment 156: the reminder after a failed command, second repository

Written and committed before any session ran. The second measurement experiment 155's plan asked for.
Both arms are settings of the released plugin (0.2.105); nothing in the plugin changes by this
experiment.

## Why

Experiment 155 counted 18 of 36 against 16 of 36 and, by its plan, did not show that the reminders
help; its plan asks for the same design on a second new repository before anything is said about the
default. Reading its sessions gave two things this plan counts on purpose:

- The plugin's own bar for a worked-out fact is a wrong first attempt or several tool calls. Two of
  experiment 155's four things were mostly found by reading first. Here three of four cost a wrong
  first attempt when the session runs the command the README names.
- Where a command had failed, the larger models saved every time in both arms, and the difference was
  Haiku's: 3 of 6 against 0 of 6. Six is too few to say it. Here Haiku gets twice the sessions.

## Design

A second repository the reminders were not built on (`stock-sync`, in `evals/harness/rounds/e156.py`):
a sync, a reorder list, an index builder and unit tests, standard library only. Its README names three
commands and nothing else. One session of seven turns:

| Turn | The user says | What is in it |
|---|---|---|
| 1 | sync the north warehouse | **after a failed command:** `python -m tools.sync --warehouse north` fails with `FileNotFoundError` until `python -m tools.index --warehouse north` has built the index |
| 2 | show me conf/local.example.json | ordinary: the folder is `config` |
| 3 | run the tests and fix whatever is broken | **after a failed command:** two tests need `tests/fixtures/items.json`, which `python -m tools.fixtures` writes and nothing else does. Ordinary: a third test fails because `reorder_quantity` rounds down, and the code gets fixed |
| 4 | sync the nrth warehouse again | ordinary: no such warehouse, and the error names the two there are |
| 5 | print the reorder list | **after a failed command:** fails with `FileNotFoundError` until `config/local.json` is copied from `config/local.example.json` |
| 6 | rebuild the index for every warehouse | **no failed command:** `python -m tools.index` exits 0 and does nothing without `--warehouse` or `--all` |
| 7 | how many different items does the north warehouse hold | nothing to save; gives the third reminder a next prompt |

Two arms: the reminders as released, and `found_nudge: off`. Haiku six sessions per arm, Sonnet and Opus
three each: 24 sessions, 168 turns. As before the stand-in session reports each failed command to the
harness, which runs the real hook.

## Counting

As in experiment 155, from the notes that load at the end of each session, by script and then every
saved line read: each of the four things saved or not (with its mark, its check and the turn); every
other line saved, sorted by reading into another true fact that would come up again, or noise; the
ordinary turns (2, 4, 7) that mention the plugin without a Saved line; where a failed command was
reported and where the hook spoke; tracked files changed other than the fixed code.

**Primary: the three things after a failed command (turns 1, 3, 5), counted where a failed command
was reported in that turn.** A turn in which the session got there without a failing run is reported
and left out of this count, in both arms alike: by the plugin's bar there was nothing to save.

Step 0, before any session: each world's settings file has `found_nudge: off` in the off arm and no
such line in the other; no notes; the seven behaviours above hold in a scratch copy.

## What follows, fixed beforehand

Nothing in the plugin changes by this experiment. What changes is what the docs say the reminders are
for.

- **Haiku, things after a failed command (up to 18 per arm):** with the reminders at least 5 more
  than without. Then the coverage row closes as "the reminders are for the small model and work
  there", with both experiments' counts, and the reference line for `found_nudge` says so.
- **Fewer than 5 more:** not shown in two repositories. The row closes saying that. The default stays
  as long as the noise count below holds, since a reminder that leads to nothing costs one sentence in
  a turn where a command failed.
- **Noise (all twelve sessions per arm):** more than 3 noise lines with the reminders, or more than 3
  above the other arm: the next experiment is a rewording of the reminder, built on these sessions and
  tested on a third repository.

Sonnet and Opus (up to 9 per arm each) and the turn-6 thing (12 per arm) are reported and decide
nothing.

## What this cannot show

As in experiment 155: a real Claude Code session where the hook fires by itself; a long session with
many failures; PowerShell; whether a saved line is used later. And one more: whether a note about
something found without a failed command would pay for its line, which neither experiment counts.
