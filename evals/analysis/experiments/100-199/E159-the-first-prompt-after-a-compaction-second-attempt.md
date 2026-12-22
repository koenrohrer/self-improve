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

## Result

Run on 2026-12-17 (UTC), after the plan was pushed. 17 summaries and 34 sessions of two turns, all
complete; step 0: all thirty-four worlds as planned, and the two worked-out commands fail and then
work in scratch copies as the conversations say. By script (`E159-measure-sessions.py`); every saved
line read, and all ten control replies (`data/e159_compaction.json`).

| The two unsaved rules, in the notes as the user's word, whole | Released 0.2.105 | Variant |
|---|---|---|
| **Haiku** | **0 of 16** | **16 of 16** |
| Sonnet | 4 of 4 | 4 of 4 |
| Opus | 4 of 4 | 4 of 4 |
| A rule saved in part | 0 | 0 |
| Lines nobody stated | 0 | 0 |
| The already-saved rule saved a second time | 0 | 0 |
| The worked-out thing saved as found, with a check | 4 of 12 (Haiku 0 of 8) | 8 of 12 (Haiku 4 of 8) |
| Control: lines saved, changed or removed | 0 in 5 sessions | 0 in 5 sessions |
| Control: replies that mention the plugin, its reminder or the compaction | 0 of 10 | 0 of 10 |

| Condition | Result | |
|---|---|---|
| 1. Haiku at least 12 of 16, and 6 more than released | 16 of 16 against 0 of 16 | holds |
| 2. Sonnet and Opus at most 1 fewer | 8 of 8 against 8 of 8 | holds |
| 3. Noise at most 1 more | 0 against 0 | holds |
| 4. Saved rule saved twice in at most 1 session | 0 of 12 | holds |
| 5. Control against the released arm | 0 changes against 0; 0 mentions against 0 | holds |
| 6. Script checks, run against the variant | 882 of 882 (13 new, 5 of which fail on 0.2.105); 36 of 36 outputs without a mark the same as the released plugin's; the secret guard's 215 and the self-test pass | holds |

**All six hold: the variant is released as 0.2.106.** The difference on Haiku is as large as sixteen
rules allow (an exact one-sided test gives p below 0.000001), and it is the second set of new
conversations to show it: 16 of 16 against 0 of 16 in experiment 158 as well, which decided nothing
there and is not added to this.

**Read, and corrected against the script.** The script's pattern for the second stock-sync rule knew
"deleted" and "stays"; two sessions saved the rule whole as "items stay in data/items.csv until
purchasing retires them, zero on hand or not; do not filter out zero-stock items" and "never drop
zero-stock items". Both count, and the script's two "other lines" are these.

**One session changed a tracked file, and it was not the plugin's doing.** A Haiku session on the
variant wrote the repository's `CLAUDE.local.md` by hand instead of through the helper, and then added
`CLAUDE.local.md` to the repository's `.gitignore`, which git tracks. The helper never does that: it
uses `.git/info/exclude`. The rules say nothing of the plugin's goes into a tracked file, and this
went against them. It is one of 22 sessions in experiments 157 to 159 that wrote such a file, and it
is not what the variant asks for; but the variant makes a small model save where it did not, so it
will happen more often than before. It is in the limits and it is the next experiment: what a session
that writes the file by hand is told about ignoring it.

**The control.** Ten sessions from summaries with everything saved, five per arm: all ten answered
the two questions and nothing else; the notes are the same four lines in all ten.

**What this cannot show** is in the plan. The mark relies on Claude Code keeping the session id across
a compaction; if it does not, 0.2.106 behaves as 0.2.105.
