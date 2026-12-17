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
