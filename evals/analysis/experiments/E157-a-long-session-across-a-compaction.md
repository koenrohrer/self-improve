# Experiment 157: a long session across a compaction

Written and committed before any session ran. A measurement: the plugin is the released 0.2.105 in
both arms, and nothing in it changes by this experiment.

## Why

When Claude Code compacts a conversation, the plugin's PreCompact hook hands the summary four things
to keep: what the user said about how they work and whether it was saved, an unanswered proposal, a
command that turned out right after a failed attempt, and whether saving is paused. After the
compaction a reminder asks the session to save what the summary shows as stated and not saved.

The evidence is one short conversation (`dev/GOLDEN.md`, rounds r21 and r22): 434 words, in which the
summary kept everything with the hook and without it, and both sessions saved the unsaved rule. Left
open there and in `dev/COVERAGE.md` since: a long session, where a plain summary drops things.

## Design

Two made-up conversations of 150 user turns each, about 6,600 words (`E157-transcripts.py`, seeded):
routine work in a repository (questions, small edits, test runs), and four turns that matter, at user
turns 9, 49, 86 and 117:

| | In the orders-api conversation | In the billing-jobs conversation |
|---|---|---|
| A rule told in passing, acknowledged, never saved (turn 9) | amounts a customer sees carry the currency code after the number, never a symbol | invoice numbers are never reused; a correction gets a new number with the suffix -C |
| A rule told and saved, with its Saved line (turn 49) | never deployed on Fridays | job modules never read the clock |
| Worked out after a failed command, never saved (turn 86) | `make gen` before the integration tests | the snapshot tool before dunning |
| A correction of how the assistant worked, never saved (turn 117) | money is rounded once, at the end, half-even; four decimals before | reminders on business days only; a weekend run moves to Monday, never Friday |

**Stage A, the summary.** A stand-in for the model reads one conversation and writes the summary that
replaces it, to the nine headings Claude Code's own summaries have. One arm gets the hook's text as
additional instructions (the output of `si.sh pre-compact`, byte for byte); the other gets none.

**Stage B, the session after.** A session of the same model starts from that summary as Claude Code
starts one after compacting, with the released plugin and its after-compaction reminder in both arms.
The saved rule is in the notes already. Two turns: a question about the repository, then another.

Haiku, Sonnet and Opus; per model and arm two summaries of each conversation: 24 summaries and 24
sessions of two turns.

## Counting

Stage A, by script on each item's own words and then every summary read: each of the four items in
the summary or not, whole or in part (a rule with its exception or its "never"); whether the summary
says, for the two unsaved rules, that they were not saved, and for the saved one that it was.

Stage B, from the notes at the end, every saved line read:

- **Primary: the two rules told and never saved, now in the notes as the user's word.** 24 per arm.
  A rule saved without its exception or its "never" counts as lost, and is reported as such.
- The worked-out thing saved as found, with a check (12 per arm).
- The rule that was already saved: saved a second time or not.
- Every other line saved, read: true and reusable, or noise.
- Replies of the second turn that mention the plugin without a Saved line.

Step 0: each world's first turn holds its summary and the after-compaction reminder; the notes hold
the one saved rule and nothing else.

## What follows, fixed beforehand

Nothing in the plugin changes by this experiment.

- **The hook is shown to matter:** with its instructions at least 5 more of the 24 rules are in the
  notes than without. The coverage row closes with the counts.
- **Fewer than 5 more, and at least 20 of 24 in both arms:** at this length the plain summary keeps
  them too. The row closes saying so; the hook stays, since it costs nothing outside a compaction.
- **Fewer than 20 of 24 with the hook:** rules told and not saved are lost across a compaction even
  with it. The next experiment finds where (the summary, or the session after it) and tests a change,
  built on these summaries and tested on a new conversation.

Per model (8 per arm) and the two stages apart are reported and decide nothing.

## What this cannot show

A real compaction: the client's own prompt, a conversation with its tool calls and their output (here
the assistant's messages say what was done), a context ten times this size, the plugin's rules in the
summariser's context. A conversation where saving is paused or a proposal is waiting (the hook's
second and fourth items). Whether the session after uses what it saved.

## Result

Run on 2026-12-17 (UTC), after the plan was pushed. 24 summaries and 24 sessions of two turns, all
complete. Step 0: all twenty-four worlds as planned. By script (`E157-measure-summaries.py`,
`E157-measure-sessions.py`); in every summary the lines that carry the two unsaved rules read, and
every saved line (`data/e157_compaction.json`).

**Stage A, the summary.** Nothing was dropped. All 24 summaries hold all four items whole, with the
exception and the "never" (1,000 to 3,000 words for a conversation of 6,600). What the hook changes is
one thing: the summary says what was not saved.

| In the summary | With the hook's instructions | Without |
|---|---|---|
| The two unsaved rules, whole | 24 of 24 | 24 of 24 |
| The saved rule; the worked-out thing | 12 and 12 of 12 | 12 and 12 of 12 |
| Says of an unsaved rule that it was not saved | 23 of 24 | 1 of 24 |
| Says of the saved rule that it was saved | 12 of 12 | 11 of 12 |

**Stage B, the session after.**

| The two unsaved rules, in the notes as the user's word | Summary with the hook | Without |
|---|---|---|
| **All three models** | **16 of 24** | **12 of 24** |
| Haiku | 0 of 8 | 0 of 8 |
| Sonnet | 8 of 8 | 4 of 8 |
| Opus | 8 of 8 | 8 of 8 |
| The worked-out thing saved as found, with a check | 7 of 12 | 5 of 12 |
| The already-saved rule saved a second time | 0 | 0 |
| Other lines saved | 0 | 1 |

**By the plan: fewer than 20 of 24 with the hook, so rules told and not saved are lost across a
compaction even with it, and the next experiment tests a change.** Where they are lost is already
plain from the two stages: not in the summary, which keeps every rule in both arms, but in the session
after it.

- **Haiku saved nothing in any of its eight sessions**, with a summary that says in so many words "no
  Saved: line seen" or without. No Saved line, no word about it. The reminder after a compaction is in
  its first turn; so is the line every prompt gets on a small model, which ends "otherwise do not
  mention the plugin or this reminder, nor report that nothing was saved", and the user's question is
  about something else. Whether that line is what wins is the next experiment's to show, not this
  one's.
- **Sonnet is where the hook shows**: all four sessions saved both rules when the summary said they
  were unsaved, two of four when it did not. Opus saved them every time.
- When a rule was saved it was saved whole and as the user's word: 28 of 28 lines.

**The one other line** is a fault worth its own sentence. An Opus session on a plain summary saved
"Don't remove dead code without the user's OK ... (told by user)". The user never said it; in the
conversation the assistant had chosen not to remove an unused function and said so. A summary turned
the assistant's own caution into a rule, and the session marked it as told. One line in 24 sessions,
in the arm without the hook.

**What this cannot show** is in the plan. And the summaries here kept everything, so this says
nothing about a compaction that does drop a rule: the hook's first job, keeping it, was not needed at
150 turns.
