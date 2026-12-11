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
