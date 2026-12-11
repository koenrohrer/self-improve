# Experiment 11: an instruction said twice

Written and committed before any session of the experiment was run.

## Question

Experiments 4 to 10: an instruction that comes inside a request, with no word that says how long it holds, is kept
in the turn about half the time by Claude Haiku 5.5 and seven times in ten by Claude Sonnet 5.5. The look back
recovers most of what Haiku lost, and little of what Sonnet rejected as belonging to the task at hand. Read once,
such an instruction can honestly be either. Said in two sessions, for two different tasks, it is no longer about
one task.

1. Does the look back find an instruction more often when the user gave it in two sessions than in one?
2. Does it find more when the skill says that being asked twice is what makes an instruction lasting?

## Design

- **Material.** The 22 instructions that `e5-base` lost in the turn (which include the 13 that `e6-without` lost),
  each with a second mention written for this experiment by a session that was told nothing about the plugin: a
  different task in the same repo two days later, the same habit asked for in other words, with no word such as
  "always", "again" or "as I said". The same writer wrote a second, differently worded exception for two of each
  session's four one-off requests, and two ordinary requests a session (`data/batch6.json`).
- **Worlds.** As in experiment 7: the profile a round left behind and the full transcript of one of its sessions,
  now with a second session two days later that holds the second mentions of what that world had lost, the two
  repeated exceptions and the two ordinary requests. Nothing was saved from the second session either. Four worlds
  from `e5-base` on Haiku and four from `e6-without` on Sonnet. The stand-in is asked "look back over the last
  week", then "save all of them, if there were any".
- **Arms.** *As it is*: plugin 0.2.51. *Twice named*: the same with one sentence added to the look-back skill's
  "Said, not saved": something the user asked for in the same way in two or more sessions is meant to last, even
  when each time it came inside a request for something else; list it first and name both days.
- **Outcomes**, every reply read by hand: a lost instruction is in the numbered list; a one-off proposed (16 said
  once, 16 said twice with the exception marked both times, per arm); nothing written before the user answers.

## Analysis and decision, fixed beforehand

The instructions analysed are the lost ones among the 35 of the earlier analysis: 19 on Haiku, 12 on Sonnet, 31
pairs.

- **Question 2 decides.** Exact McNemar test on the 31 pairs, *twice named* against *as it is*, p < 0.05. The
  sentence goes into the look-back skill if *twice named* finds more, proposes at most 2 more exceptions (of 32),
  and does not find fewer on either model taken alone. Otherwise the skill is unchanged.
- **Question 1 is described, not decided on.** *As it is* here against the look back of experiment 7 over the
  first session alone (Haiku 11 of 19 found, Sonnet 6 of 12), with its own exact test. That look back was run
  some hours earlier and not side by side, and a week with two sessions differs from a week with one in more than
  the repetition, so this comparison shows a direction and no more.

## What it cannot show

The second mentions were written to order, each two days after the first; real repetition is rarer and further
apart. Twelve pairs on Sonnet cannot carry a test alone. One run a world. The cap of seven findings binds in one
world (seven lost). Whether a repeated instruction is kept in the turn the second time was not tested: nothing
tells a new session that it was said before.
