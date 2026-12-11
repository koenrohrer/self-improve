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
