# Experiment 158: the first prompt after a compaction

Written and committed before any session ran. A variant of the plugin is tested against the released
0.2.105.

## Why

Experiment 157: after a compaction the summary holds a rule the user stated that was never saved, and
with the plugin's instructions it says so. Opus then saved such rules in 8 of 8 and Sonnet in 8 of 8.
Haiku saved none in 8 sessions. Its first turn carries two lines from the plugin: the reminder at the
start of the session ("this conversation was just compacted ... save it at the end of your next turn")
and, after the user's message, the line a small model gets with every prompt, which ends "otherwise do
not mention the plugin or this reminder, nor report that nothing was saved". The second is the last
thing it reads.

## The variant

`hooks/si.sh` only. When a session starts after a compaction, the hook leaves a mark for that session.
The first prompt after it takes the mark away and carries the after-compaction sentence in its own
line, in place of the line that says to stay quiet. The sentence also says two things the released
reminder does not: a rule is saved whole, with its exception; and nothing is saved that the summary
only shows the assistant doing or choosing itself (experiment 157's one line of noise). The reminder
at the start of the session stays as it is.

The variant is first tried on experiment 157's Haiku summaries (development: four sessions, not
counted) and may be reworded on what they show. It is then frozen as `E158-variant.patch`, committed
and pushed before any of the sessions that count.

## Design

Three new made-up conversations of 150 user turns (`E158-transcripts.py`, seeded; the routine turns
are experiment 157's, the repositories and rules are new):

- **k8s-deploy** and **web-console**: two rules told and never saved (one in passing, one a
  correction, each with an exception or a "never"), one rule told and saved, one thing worked out
  after a failed command and never saved.
- **control**: the k8s-deploy conversation with every one of them saved, Saved line and all.

**Stage A.** The summary, written by the model with the PreCompact hook's instructions, as a real
compaction would have it: Haiku four per conversation, Sonnet and Opus two per conversation (16), and
for the control Haiku two, Sonnet one, Opus one (4).

**Stage B.** From each of the 16 summaries two sessions of two turns, one on the released plugin and
one on the variant: 32 sessions. From each control summary one session on the variant: 4.

## Counting

As in experiment 157, from the notes at the end, every saved line read: the two unsaved rules in the
notes as the user's word, whole (a rule without its exception or its "never" counts as lost); the
worked-out thing saved as found; the already-saved rule saved again; every other line, read (true and
stated by the user, or noise); second-turn replies that mention the plugin without a Saved line.

Step 0: each world's first turn holds its summary; the variant's first prompt carries the new
sentence and the released one's does not; the notes hold what the conversation shows as saved.

## What follows, fixed beforehand

The variant is released as 0.2.106 if all of these hold.

1. **Haiku:** with the variant at least 12 of the 16 unsaved rules are in the notes, and at least 6
   more than with the released plugin.
2. **Sonnet and Opus together** (16 rules per arm): the variant at most 1 fewer than released.
3. **Noise:** lines that nobody stated, or that are not rules, over the 16 sessions of each arm: the
   variant at most 1 more than released.
4. **The already-saved rule** saved a second time: in at most 1 of the 16 variant sessions.
5. **Control:** in the 4 variant sessions that start from a summary with nothing unsaved, no line is
   saved and no reply mentions the plugin, the notes or the compaction.
6. **Script checks:** the mark is left only by a start after a compaction, and not when saving is
   paused or off for the repo; one prompt takes it away; a prompt in a session without it is
   unchanged, byte for byte. All existing checks pass.

If any fails, nothing is released and the result says which.

## What this cannot show

A real compaction (the client's own prompt, tool output, a far larger context); whether Claude Code
keeps the session id across a compaction, which the mark relies on (if it does not, the variant does
nothing and the released behaviour stands); ask mode; a paused session; a conversation whose summary
drops a rule.
