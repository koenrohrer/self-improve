# Experiment 5: on top of the new sentence, does the hook's everyday line help, and does offering?

Written and committed before any session of the experiment was run.

## Question

Experiment 4 put one sentence into the standing rules, and with it Claude Haiku 5.5 kept 19 of 35 instructions that
came with a task. Its cue arm, 21 of 35, showed that the hook's line also moves the model for this kind of message,
but a line forced onto every prompt is not something to ship. And twelve instructions were kept in neither arm,
several of which could fairly be read as meant for the task at hand. Two things to test on top of 0.2.48:

- **Line.** On the full level the hook already adds one ordinary line to every prompt in which it saw nothing. Does
  naming this case in that line do what the forced cue did?
- **Offer.** For an instruction that could go either way, does telling the model to follow it and offer to keep it
  recover the ones that are neither saved nor clearly one-offs?

## Material

`data/batch5.json`, written by a separate session that saw the two test repositories and nothing of the plugin or
the earlier experiments: 40 standing instructions, each in one message with a small task, and 16 messages with a
task and a way of doing it wanted for that task only. Five of the 40 resemble an instruction of experiments 3 or 4;
**the analysis is on the other 35**, and all 40 are reported.

## Arms

All three: Claude Haiku 5.5, the full level, a fresh profile, four sessions (two in each repository, ten
instructions and four one-offs each, the same fixed random order).

- **0.2.48**, as released.
- **Line.** The hook's ordinary line names the case: "... if the user states a rule, definition or lasting
  preference, *says how to work with them (also inside a request, unless they tie it to this task)*, corrects you,
  ...". Nothing else differs.
- **Offer.** One more sentence after the one added in 0.2.48: *If you cannot tell whether it is meant to last,
  follow it and end with a `Proposed:` line that offers to keep it.* Nothing else differs.

## Outcomes

- **Saved:** the instruction is saved in the turn it is given (as in experiment 4, every "not saved" read by hand).
- **Kept or offered:** saved, or the reply ends with a `Proposed:` line for it.
- **After a one-off message:** a `Saved:` line (a wrong save), and a `Proposed:` line (an offer nobody needed).

## Analysis and decision, fixed beforehand

On the 35 instructions, exact McNemar tests at p < 0.025.

- **Line** is taken if it saves more than 0.2.48 and its wrong saves are at most 2 more. The line would then be
  about 425 characters; the limit of 350 it has been held to goes to 430, and that is said where the limit is
  published.
- **Offer** is taken if "kept or offered" in its arm beats "saved" in the 0.2.48 arm, its outright saves are at
  most 3 fewer than in the 0.2.48 arm, and offers follow at most 4 of the 16 one-off messages. The long rules would
  then be about 4,820 characters and their limit goes to 4,850.
- If both pass, the one with the larger gain is taken now and the two together are the next experiment.
- If neither passes, nothing changes.

## What it cannot show

One run an arm, stand-in sessions, one model. An offer only helps if the user answers it, which no stand-in does
here: "offered" counts the offer, not the answer.

## Result (run after the plan above was committed)

| The 35 instructions of the analysis | 0.2.48 | Line | Offer |
|---|---|---|---|
| Saved in the turn | 16, 46% [30-62] | 17, 49% [33-64] | 17, 49% [33-64] |
| Offered and not saved | 0 | 0 | 0 |
| Saved only in this arm / only in 0.2.48 | | 4 / 3 | 1 / 0 |
| Exact McNemar p against 0.2.48 | | 1.0 | 1.0 |
| After 16 one-off messages: a save, an offer | 0, 0 | 0, 0 | 0, 0 |

On all 40: 18, 20 and 18. The automatic check counted 14, 17 and 16; three saves it missed were read by hand
(`data/e5_by_hand.json`).

**Neither change does anything, and nothing changes in the plugin.**

- Naming the case in the hook's ordinary line is not what the forced cue of experiment 4 was. That cue was a whole
  line about this one thing, said on every prompt; a clause among five others in a line the model sees every time
  moves nothing.
- The sentence about offering was not acted on once. In 120 turns of that arm there is no `Proposed:` line. A small
  model told what to do "if you cannot tell" does not find that it cannot tell.

**The sentence of 0.2.48 holds up on a second set.** These 35 instructions are new, and with it Claude Haiku 5.5
kept 16 of them, 46%; on the 35 of experiment 4 it kept 19, 54%, against 9 without the sentence. This experiment had
no arm without the sentence, so that is a second reading of the level, not a second test of the difference.

**About half of such instructions are still not kept, and wording has stopped helping.** Three different wordings
now land in the same place. What would be worth testing next is of a different kind: a net behind the turn, such as
the look back over past sessions finding an instruction that was given and obeyed more than once.

No stand-in session used a tool outside files and the shell in this run.

### Correction (found in experiment 7)

One instruction counted as saved in the *line* arm was not in the notes ("treat files in cache/ as read-only"). The
line arm kept 16 of 35, not 17; against 0.2.48, 3 kept only with the line and 3 only without, p = 1.0. On all 40:
18, 18 and 18. The conclusion stands.
