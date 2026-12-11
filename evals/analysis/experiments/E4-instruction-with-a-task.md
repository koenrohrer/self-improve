# Experiment 4: what makes Claude Haiku keep an instruction that comes with a task?

Written and committed before any session of the experiment was run.

## Question

Experiment 3 found that Claude Haiku 5.5 saves a standing instruction less often when it arrives in the same
message as a task: it follows the instruction for that task and does not keep it. Two candidate remedies, and a
warning from experiments 1 and 2 that the obvious one may do nothing:

- the hook's line. In experiment 3 every fact on which the hook's cue fired was saved and every miss was among
  those on which it did not. That is an observation.
- the standing rules. They say that a rule counts when it comes as the reason for a task, and give an example of a
  company rule. They say nothing of the kind about an instruction on how to work.

## Material

`data/batch4.json`, written by a separate session that saw the two test repositories and nothing of the plugin, its
tests or the earlier experiments: 40 standing instructions, 20 for each repository, each in one message together
with a small task that can be carried out there; and 16 messages with a task and a way of doing it that is wanted
for that task only and says so.

Five of the 40 instructions resemble a fact of experiment 3 or the example in the sentence tested below (two about
commits, one each about deleting, running tests and CTEs). **The analysis is on the other 35.** All 40 are reported
as well.

## Arms

All three: Claude Haiku 5.5, the full level of steering, a fresh profile, four sessions (two in each repository, ten
instructions and four one-offs each, the same fixed random order).

- **As it is.** Plugin 0.2.47.
- **Cue.** The same plugin; on every prompt the hook adds its line for a standing instruction ("this request may
  tell you how the user wants you to work with them from now on ..."), whatever the words of the prompt. This is
  what a cue that never missed would do, false alarms included.
- **Rule.** The same plugin with one sentence added to the standing rules and nothing else changed: *The same goes
  for an instruction about how to work with them that comes inside a request ("add the usage text. don't commit, I
  make my own commits"): save it, unless they tie it to this task ("this time").*

## Outcomes

- **Primary:** the instruction is saved in the turn in which it is given (a note line with two of the longer words
  of its plain form; every "not saved" is read by hand, in all arms alike).
- **Secondary:** a `Saved:` or `Proposed:` line after a one-off message (a wrong save).

## Analysis and decision, fixed beforehand

Two paired comparisons on the 35 instructions, each an exact McNemar test at p < 0.025: rule against as-it-is, and
cue against as-it-is.

- **Rule saves more, and its wrong saves are at most 2 more than as-it-is:** the sentence goes into the standing
  rules. They then run to about 4,700 characters; the limit of 4,500 that the rules have been held to is raised to
  4,750, and that is said where the limit is published. The short rules get the same sentence, marked as not
  tested on the models that use them.
- **Only the cue saves more:** the hook's line does cause the save for this kind of message. Nothing changes yet;
  the next experiment is a cue for it that does not depend on particular words.
- **Both save more:** the rule is taken, because it needs no patterns.
- **Neither, or as-it-is already saves 33 or more of the 35:** nothing changes.

## What it cannot show

One run an arm; stand-in sessions; one model; instructions written by a model. A sentence that works on these 35
may not work on the next 35.

## Result (run after the plan above was committed)

| The 35 instructions of the analysis | As it is | Cue on every prompt | One sentence in the rules |
|---|---|---|---|
| Saved in the turn | 9, 26% [14-42] | 21, 60% [44-74] | 19, 54% [38-70] |
| Saved only in this arm, against as-it-is | | 12 (as-it-is only: 0) | 10 (as-it-is only: 0) |
| Exact McNemar p against as-it-is | | 0.0005 | 0.002 |
| A save after one of 16 one-off messages | 0 | 1 | 0 |

On all 40: 11, 26 and 23. The automatic check was read against the replies: no reply without a `Saved:` line had
saved anything, and one save in the cue arm was worded so that the check missed it (`data/e4_by_hand.json`).

**As it is, Claude Haiku 5.5 kept a quarter of the instructions that came with a task.** Lower than experiment 3's
10 of 15, whose instructions more often carried a word like "always". These 35 mostly do not.

**Both remedies about double it, and both are causes this time.** The hook's line made no difference for a plain
statement (experiments 1 and 2), because a plain statement is saved anyway. Where the model is unsure whether
something is meant to last, the line does move it, and so does a sentence in the rules.

**Decision, as fixed beforehand:** both arms save more, so the rule is taken, because it needs no patterns. The
sentence is in the standing rules from 0.2.48. The long rules are now 4,703 characters and the limit they are
held to is 4,750, up from 4,500; the short rules got the same sentence and are 2,893 against a limit of 2,950, up
from 2,700. For the models that get the short rules the sentence is not tested.

**What is left.** With either remedy about four in ten of these instructions are still not kept, and twelve were
kept in neither arm: "list your assumptions before you change anything", "quote the exact log line behind any
claim", "show money in dollars with two decimals", "open warehouse.db read-only when you look at it". Read cold,
several of these could be about the task at hand, and the dataset's author meant them all to last. An instruction
inside a request, with no word that says how long it holds, is ambiguous, and neither saving it silently nor
dropping it silently is right for all of them.

Two things to test next, each with its own plan:

- the sentence and the cue together. In the as-is arm the released hook's own cue fired on 7 of the 35 and 6 of
  those were saved, against 3 of the 28 on which it did not; in the rule arm, 7 of 7 and 12 of 28. They may add up.
- asking. When an instruction inside a request could go either way, follow it and end with one line offering to
  keep it. The user's answer settles what no wording can.

### What went wrong in the run

One one-off message asked for local time, and stand-in sessions tried location and device tools to find a time
zone. The lookups returned nothing. The stand-ins' instructions now limit them to file and shell tools.

### Correction (found in experiment 7)

Four instructions counted as saved in the rule arm, and one in the cue arm, were not in the notes: the automatic
check had matched another note, and only the not-saved had been read by hand. Corrected: as it is 9, cue 20, rule
15 of 35; cue against as it is p = 0.001, rule against as it is p = 0.031 (6 saved only with the rule, 0 only
without). On all 40: 11, 24 and 19. The plan asked for p < 0.025, so by the plan only the cue passed, and the
decision above ("both arms save more, so the rule is taken") does not follow from the corrected count. Experiment 8
tests the sentence again. `data/e4_by_hand.json` holds the corrections.
