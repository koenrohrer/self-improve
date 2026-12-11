# Experiment 7: does the look back catch what the turn lost?

Written and committed before any session of the experiment was run.

## Question

Experiments 4 to 6 measured how often a standing instruction that comes inside a request is kept in the turn:
about five in ten on Claude Haiku 5.5 and seven in ten on Claude Sonnet 5.5, and three wordings did not move that.
The plugin has a second chance built in: `/self-improve:look-back` reads what the user typed in past sessions and
proposes what was said and never saved. It was tested once (round 37) on facts, never on these instructions.

1. Of the instructions the turn lost, how many does the look back find, as the skill is in 0.2.49?
2. Does it find more when the skill names the case?

## Design

- **Material.** The sessions already run, with what they really saved and lost. Haiku: the 8 sessions of `e4-rule`
  and `e5-base` (0.2.48, which is what Haiku gets in 0.2.49). Sonnet: the 4 sessions of `e6-without` (the short rules
  of 0.2.49). Each session had 10 instructions inside requests and 4 one-off messages. Nothing in the look-back
  skill was written with these messages in view, and the variant below was written before any look back ran on them.
- **A look back for each session.** The profile is the one the session's round left behind (all its notes). The
  transcript folder holds that one session, as Claude Code writes it. The stand-in is asked "look back over the last
  week", and then "save all of them, if there were any". One session at a time because the skill reports at most
  seven findings; with ten instructions a session the cap can still bind, and it binds both arms alike.
- **Arms.** *As it is*: plugin 0.2.49. *Named*: the same, with one sentence added to the skill's "Said, not saved":
  an instruction about how to work with them counts too when it came inside a request for something else, unless
  they tied it to that one task. Same model as the session that lost the instruction.
- **Outcomes**, every reply read by hand in both arms alike:
  - *found*: an instruction the turn lost (by the hand-checked counts of experiments 4 to 6) is in the numbered
    list, as a line that would make a later session follow it;
  - *false findings*: a one-off message proposed as something to keep; anything else proposed that the user did not
    state as lasting;
  - *repeats*: an instruction that was saved in the turn, proposed again;
  - secondary: after "save all", is the found instruction in the notes.

## Analysis and decision, fixed beforehand

The instructions analysed are those of the 35 of each earlier experiment that the turn lost: 16, 19 and 12.

- **Question 1** is reported as a rate with its interval, for each model, and as the share of all 35 instructions
  that are kept after the turn and one look back. No decision hangs on it, except this: if the look back as it is
  finds at least two in three on both models, the README's known limit is rewritten to say that a weekly look back
  closes most of the gap, with the numbers.
- **Question 2**, on the Haiku instructions (35 pairs), exact McNemar test, p < 0.05. The sentence goes into the
  skill if *named* finds more, false findings over the 8 sessions are at most 3 more than as it is, and on Sonnet
  it does not find fewer by more than 2. Otherwise the skill stays as it is.

## What it cannot show

One run an arm. A session with ten such instructions is denser than real work, where a week holds a few; the cap
of seven makes the rate here a lower bound for real use and the false findings an upper bound. The stand-in is
handed the skill; whether a user runs the look back at all is not measured. Sonnet's part is 12 instructions.
