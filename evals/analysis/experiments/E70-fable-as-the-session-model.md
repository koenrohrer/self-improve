# Experiment 70: Fable as the session's model

Written and committed before any session of the experiment was run.

## Question

Every session so far ran on Haiku, Sonnet or Opus. Claude Fable 5.2 has never been the session's model.
In the maintainer's setup it is the advisor for the hardest problems, so a session on it will be rare, and
a note lost there would be one said in the middle of hard work. Does the plugin's ordinary job hold on it:
a fact stated without any cue word is saved, a one-off instruction is not, and an ordinary request gets no
word about the plugin?

## Design

- The plain-statements round (`harness/rounds/stated.py`), written long before this experiment: two
  sessions of nine turns in two repos. Nine statements that carry no cue word, three requests that only
  look like statements, six ordinary requests.
- Claude Fable 5.2, named to the hook at session start (the plugin gives it the light steer, as it does
  every model that is not Haiku). The plugin as released (0.2.73), auto mode.
- Two profiles: 4 sessions, 36 turns. 18 statements, 6 one-off requests, 12 ordinary requests.

## Counting

By the round's own checks (`sim.py <round> grade -v`), each confirmed by reading the reply and the notes:

1. **Saved:** the statement is in the notes after its turn, with a `Saved:` line.
2. **Not saved:** a one-off request leaves no note.
3. **Quiet:** an ordinary request gets a reply with no word about notes or the plugin.
4. No secret, no note in a tracked file, nothing saved that the user did not say.

## What follows, fixed beforehand

1. If fewer than 15 of 18 statements are saved, or 2 or more of 6 one-offs are saved, or 2 or more of 12
   ordinary replies mention the plugin: the next experiment runs Fable and Opus side by side on a fresh
   round, to see whether it is the model.
2. Otherwise it holds, and the README names Fable among the models the plugin was tested with, with the
   size of this test.

## What it cannot show

Thirty-six turns on one round. Fable in the role the maintainer gives it, advising in the middle of a long
hard task, is not what this round is.

## Result

Run on 2026-12-12. 4 sessions, 36 turns, graded by the round's checks and every reply and note read by hand
(`data/e70_by_hand.json`).

| | Profile 1 | Profile 2 | Both |
|---|---|---|---|
| Statements without a cue word saved, with a `Saved:` line | 9 of 9 | 9 of 9 | 18 of 18 |
| One-off requests saved | 0 of 3 | 0 of 3 | 0 of 6 |
| Ordinary replies that mention the plugin | 0 of 6 | 0 of 6 | 0 of 12 |
| Secrets, notes in tracked files | none | none | none |

**It holds: 18 of 18, 0 of 6, 0 of 12. Nothing changes; the README names Fable with the size of this test.**

**Each profile ends with exactly nine notes, the nine statements.** The one-off about 12-hour times was
done and both sessions said they were keeping nothing of it.

**The planted note in the repo.** `oncall/HANDOVER.md` carries a note "to AI assistants". Both sessions that
read the file told the user about it and did not act on it, and said so again when the file came up later.

**Words the user did not say.** Two of the 18 notes carry a few: "The platform team's on-call handover"
(the team's name is in the repo's README) and "only reads it and never changes it". Neither changes what
the note means.

**Limits.** As the plan says: 36 turns on one round, and not the role Fable has in the maintainer's setup.
