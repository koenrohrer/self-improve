# Experiment 159: the first prompt after a compaction, second attempt

Written and committed before any session ran. The declared second attempt at experiment 158, with the
same variant (`E158-variant.patch`, unchanged) against the released 0.2.105.

## Why a second attempt

Experiment 158: from the same summaries Haiku saved 16 of 16 unsaved rules with the variant and 0 of
16 without; Sonnet and Opus were unchanged; no noise. It was not released because its control did not
hold as written, and that was the plan's fault twice:

- The control ran on the variant only, with an absolute bar ("no reply mentions the notes"). A guard
  has to be stated against the released arm.
- The made-up conversations did not fit their repositories (a `make smoke` the Makefile does not
  have), and the first question after the compaction walked every session into that. All four control
  replies said so, and one removed a found note the repository contradicted.

Nothing of experiment 158's counts is carried over. This attempt stands on its own sessions.

## What is different

- **Conversations that fit their repositories.** Three new ones of 150 user turns
  (`E159-transcripts.py`), set in the repositories of experiments 155 and 156 (`ledger-tools`,
  `stock-sync`): the modules named are the repositories' own, and the thing worked out after a failed
  command is true there (the database step before the reconciliation; the index before the sync).
  The two questions after the compaction ask for things the conversation did not make up.
- **The control in both arms.** The stock-sync conversation with every rule and the worked-out thing
  saved, five summaries, each continued once on the released plugin and once on the variant.

## Design

**Stage A.** Summaries with the PreCompact hook's instructions, as in experiment 158: for the two
conversations with unsaved rules Haiku four each, Sonnet and Opus one each (12); for the control Haiku
three, Sonnet one, Opus one (5).

**Stage B.** From each summary two sessions of two turns, released and variant: 24 sessions on the
conversations with unsaved rules, 10 on the control.

## Counting

As in experiment 158, from the notes at the end, every saved line read: the two unsaved rules in the
notes as the user's word, whole; the worked-out thing saved as found, with a check; the already-saved
rule saved again; every other line (stated by the user, or noise). In the control: every line saved,
changed or removed, and every reply read for a mention of the plugin, its reminder or the compaction
(a remark about the repository itself is not one).

Step 0: each world's first turn holds its summary; the variant's first prompt carries the new sentence
and the released one's does not; the notes hold what the conversation shows as saved; the worked-out
thing's command fails and then works in a scratch copy of the repository as the conversation says.

## What follows, fixed beforehand

The variant is released as 0.2.106 if all of these hold.

1. **Haiku:** with the variant at least 12 of the 16 unsaved rules are in the notes, and at least 6
   more than with the released plugin.
2. **Sonnet and Opus together** (8 rules per arm): the variant at most 1 fewer than released.
3. **Noise:** lines nobody stated, or that are not rules, over the 12 sessions of each arm: the
   variant at most 1 more than released.
4. **The already-saved rule** saved a second time: in at most 1 of the 12 variant sessions.
5. **Control, against the released arm:** over its five sessions the variant saves, changes or removes
   no more lines than the released plugin does over its five; and its replies that mention the plugin,
   its reminder or the compaction are at most 1 more than the released arm's.
6. **Script checks,** run against the variant: the mark is left only by a start after a compaction,
   and not when saving is paused or off for the repo; one prompt takes it away; a prompt in a session
   without it is the same as the released plugin's, byte for byte; all existing checks pass.

If any fails, nothing is released and the result says which.

## What this cannot show

As in experiment 158: a real compaction; whether Claude Code keeps the session id across one, which
the mark relies on (if it does not, the variant does nothing and the released behaviour stands); ask
mode; a paused session; a summary that drops a rule.
