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

## Result (run after the plan above was committed)

### First, a correction to experiments 4 to 6 that this run forced

Reading the look backs showed four instructions proposed as "said, not saved" that experiment 4 had counted as
saved in the turn. They were not in the notes. The automatic check looks for the instruction's key words anywhere
in the notes, and another note had matched ("ask before creating a new file in queries/" for "edit existing files
only"). In experiments 4 to 6 only the *not saved* had been read by hand. Every *saved* whose reply carries no
`Saved:` line has now been read too, in all arms of experiments 1 to 6:

| | As published | Corrected |
|---|---|---|
| E4 as it is / cue / rule sentence, of 35 | 9 / 21 / 19 | 9 / 20 / 15 |
| E4 rule against as it is, exact McNemar p | 0.002 | 0.031 |
| E5 0.2.48 / line / offer, of 35 | 16 / 17 / 17 | 16 / 16 / 17 |
| E6 without / with, of 35 (of 40) | 23 / 26 (27 / 30) | 23 / 26 (27 / 29) |

Experiments 1 to 3 are unchanged (their saves without a line are in the notes). Experiments 5 and 6 keep their
conclusions. **Experiment 4 does not:** its plan asked for p < 0.025, and the sentence that went into the rules in
0.2.48 now stands at p = 0.031. By that plan only the cue passed. Experiment 8 puts the sentence to a second test
before anything is changed on the strength of either number.

The instructions the turn lost are therefore 20, 19 and 12 (not 16, 19 and 12).

### The look back

| Instructions the turn lost | As it is | Named |
|---|---|---|
| Haiku: found, of 39 | 27, 69% [54-81] | 29, 74% [59-85] |
| Haiku: found only in this arm | 2 | 4 |
| Haiku: exact McNemar p | | 0.69 |
| Sonnet: found, of 12 | 6, 50% [25-75] | 7, 58% [32-81] |
| One-off messages proposed, of 48 | 0 | 0 |
| Proposed again though already kept | 0 | 2 (both held by a skill, not a note) |

After "save all", 25 and 28 of the Haiku findings and 6 and 7 of the Sonnet ones are in the notes by the automatic
check; the others were saved in words the check does not match or were merged into an existing note.

**Question 1. The look back as it is recovers about two in three of what the turn lost, and proposed none of the
48 one-off messages.** Kept after the turn and one look back: Haiku 58 of 70 (83%), up from 31; Sonnet 29 of 35
(83%), up from 23. The condition set beforehand for rewriting the README's limit, two in three on both models, is
met on Haiku (69%) and not on Sonnet (50%, on 12 instructions), so the limit is not rewritten to say the gap is
mostly closed; the numbers are given there as they are.

**Question 2. Naming the case in the skill adds nothing that can be told from chance** (p = 0.69), so the skill
stays as it is.

**What the look back still misses.** Two sessions got "Nothing was missed" although instructions had been lost:
"give the answer first, then at most two sentences of reasoning", "mention in one line any related file you looked
at but left unchanged". Also missed in both arms: "list your assumptions before you change anything", "list every
file you opened", "give file paths relative to the repo root". These read like wishes about one answer. They are
the same instructions the turn loses, and reading them a second time does not change how they read.

**Limits seen in the run.** One session had eight lost instructions and the cap of seven. The look back was run by
the model that had lost the instruction; a user on Haiku who runs the look back on Sonnet was not tested.
