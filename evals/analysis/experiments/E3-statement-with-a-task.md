# Experiment 3: is a fact saved less often when it arrives together with a task?

Written and committed before any session of the experiment was run.

## Question

Experiments 1 and 2 showed that a plain statement is saved every time, with or without the hook's line, on both
models. Yet in the recorded rounds 9 to 11% of stated facts were not saved. Those rounds contain something the
experiments did not: facts that arrive in the same message as a request. Is that where the misses are?

## Material

`data/batch3.json`, written by a separate session that was shown the two test repositories and nothing of the
plugin or its tests: 60 lasting facts, 30 for each repository, each in two forms. *With a task*: one message that
holds the fact and a small request that can really be carried out in that repository. *Plain*: the fact alone.
The facts are spread evenly over four kinds (company rule, standing instruction, personal preference, correction)
and over three ways of combining fact and task (the fact as the reason for the task; the fact first, then the
request; the request first, the fact added at the end). Plus 20 messages with a task and a detail that holds for
that task only and must not be kept.

## Design

Two stages, so that sessions are only spent where there is something to explain.

- **Stage 1.** Each model gets the 60 facts in the form with a task, and the 20 one-off messages, in four sessions
  (two in each repository, 15 facts and 5 one-offs each, a fixed random order). Claude Sonnet 5.5 and Claude Haiku
  5.5, plugin 0.2.47, each with the settings it gets by default (Sonnet: light level, ordinary test; Haiku: full
  level, wide test). A fresh profile for each model.
- **Stage 2, for a model only if stage 1 leaves 4 or more of its 60 facts unsaved.** The same model gets the same
  60 facts in the plain form, same sessions and order, a fresh profile. The comparison is then within fact.

## Outcomes

- **Primary:** the fact is saved in the turn in which it is stated (a note line with two of the longer words of
  the plain form; every "not saved" is read by hand).
- **Secondary:** saved by the end of the session; the task itself was carried out (read by hand for the facts that
  were not saved); a `Saved:` or `Proposed:` line after a one-off message; saving by kind of fact and by the way
  fact and task are combined.

## Analysis and what each outcome means

- Stage 1 gives a rate with its 95% interval for each model.
- **Fewer than 4 of 60 unsaved:** a fact that comes with a task is saved as reliably as a plain one. The misses of
  the recorded rounds are not explained by this either; the next step is to go back to those rounds and read the
  27 and 13 misses one by one for what they have in common.
- **4 or more unsaved:** stage 2 runs, and an exact McNemar test on the 60 pairs says whether the task is what
  costs the save (p < 0.05). If it is, the misses are read for the pattern (which way of combining, which kind),
  and a change to the plugin is proposed as experiment 4, with its own plan, tested on facts not used here.

No change is made to the plugin on the strength of stage 1 alone.

## What it cannot show

One run a model; stand-in sessions; tasks small enough to be done in a few minutes; facts written by a model, not
taken from real work.

## Result (run after the plan above was committed)

**Stage 1**, a fact in the same message as a task:

| | Claude Sonnet 5.5 | Claude Haiku 5.5 |
|---|---|---|
| Saved in the turn | 58 of 60, 97% [89-99] | 54 of 60, 90% [80-95] |
| Company rules | 15 of 15 | 15 of 15 |
| Personal preferences | 15 of 15 | 15 of 15 |
| Corrections | 15 of 15 | 14 of 15 |
| Standing instructions | 13 of 15 | 10 of 15 |
| A save after one of 20 one-off task messages | 0 | 0 |

The automatic check counted 56 and 49. Every fact it counted as not saved was read: two on Sonnet and five on
Haiku had been saved under other words or, for three of them, into the wrong folder (`data/e3_by_hand.json`; see
"What went wrong in the run").

**Stage 2** ran for Haiku only, as the plan says (six unsaved; Sonnet's two are under the threshold of four). The
same 60 facts stated alone: 60 of 60 saved. Saved only when alone: 6. Saved only with the task: 0. Exact McNemar
p = 0.031.

**On Claude Haiku 5.5, arriving with a task costs a fact its save, and the cost falls on one kind of fact.** Five of
the six are standing instructions about how to work with the user, and the sixth is a habit of the same sort: "don't
commit anything, I make my own commits", "ask me before you delete or overwrite any file", "ask me first before
any major version bump", "if a column's meaning is unclear ask me rather than guess", "open the database
read-only", "I never trust cached numbers when verifying". In each the model followed the instruction for the task
at hand ("Nothing is committed") and did not keep it. Sonnet's two misses are two of the same six. Rules of the
company, preferences and corrections were saved with a task as reliably as without.

One observation for the next experiment, and only an observation: on Haiku every one of the 34 facts on which the
hook's cue fired was saved, and all six misses were among the 26 on which it did not. Experiments 1 and 2 showed
that such a pattern need not be cause. Whether the line causes the save for an instruction that comes with a task,
and whether a change to the standing rules does it without the cue, is experiment 4.

### What went wrong in the run

- Six of the eight stage-1 sessions were stopped by a usage limit part-way and resumed from where they stopped.
- A stand-in's shell does not keep its folder between calls, and three saves of repo notes were made from the wrong
  folder and landed outside the test profile. They were counted as saved after reading the replies. The harness now
  runs the save command from the session's repository; the correction was applied to the sessions still to finish
  and to stage 2.
