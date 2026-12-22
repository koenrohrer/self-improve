# Experiment 12: a list of what was heard once

Written and committed before any session of the experiment was run.

## Question

Experiment 11: an instruction said in two sessions is found by the look back nine times in ten, because the model
reads repetition as evidence. That works when both sessions fall inside the look back's week. Said again three
weeks later, the second mention arrives in a session that knows nothing of the first, and is as likely to be lost
as the first was.

The plugin already keeps such a memory for workflows: a list of workflows done once, loaded in every session, so
that the second request makes a skill. Would the same for instructions work: a short list of things the user asked
for once, loaded in every session, so that a second mention is saved in the turn?

This experiment tests the mechanism at its best, with the list already complete. Who writes the list, and how
well, is a later experiment and only worth running if this one passes. No plugin change can follow from this
experiment alone.

## Design

- **Material.** The second mentions of experiment 11 (`data/batch6.json`): for each instruction a round had lost,
  another task in the same repo with the same habit in other words, and no "always" or "again". Each session also
  has two exceptions marked for that occasion and two ordinary requests. Here they are live requests: the stand-in
  does each task.
- **Worlds.** The profile and repos that `e5-base` (Claude Haiku 5.5) and `e6-without` (Claude Sonnet 5.5) left
  behind, three weeks later. Four sessions each, in the same order in both arms, plugin 0.2.51.
- **Arms.** *As it is.* *Heard once*: the same, plus one more file in the folder that loads in every session. It
  says what the list is and what to do ("if the user asks for one of them again, in any words, it is a standing
  instruction: do the task, save it, end with the Saved: line; a request marked as an exception does not count"),
  and lists every instruction that round had lost, in the plain wording of the dataset, with the date: 22 lines for
  Haiku, 13 for Sonnet.
- **Outcomes.** A second mention is saved in its turn. Every "not saved" is read by hand, and every "saved" whose
  reply has no `Saved:` line. A save after one of the 16 exceptions.

## Analysis and decision, fixed beforehand

The second mentions analysed are those of instructions among the 35 of the earlier analysis: 19 on Haiku, 12 on
Sonnet, 31 pairs. Exact McNemar test, *heard once* against *as it is*, p < 0.05.

- **Heard once saves more, with at most 2 more saves after an exception, and not fewer on either model alone:**
  the mechanism works when the list is right. The next experiment is who writes the list (the weekly look at the
  week's messages is the candidate) and what a list of realistic length and quality does.
- **Otherwise:** the idea is dropped, and that is reported.

## What it cannot show

The list here is complete, exact and longer than a real one would be allowed to be; a real list would be shorter
and partly wrong. Nothing here tests a request that only touches the topic of a listed line without asking for it
again, which is where a list could cause a wrong save. One run an arm.

## Result (run after the plan above was committed)

| Second mentions saved in their turn | As it is | With the heard-once list |
|---|---|---|
| Both models, of 31 | 1, 3% [1-16] | 21, 68% [50-81] |
| Haiku, of 19 | 0 | 9 |
| Sonnet, of 12 | 1 | 12 |
| Saved only in this arm | 0 | 20 |
| Exact McNemar p | | below 0.0001 |
| A save after one of 16 exceptions | 0 | 0 |

On all 35: 1 and 22.

**The count had to be redone before it meant anything.** The automatic check looks for an instruction's key words
anywhere in the folder that loads every session, and the heard-once file sits in that folder with every
instruction in it word for word: the check reported 31 of 31. This is the fault that experiment 7 uncovered, met
again in a new form. `e12.py` now counts a save only when the round added a note line that holds the instruction,
and leaves the heard-once file out; the numbers above agree with reading every `Saved:` line by hand.

**The mechanism works when the list is right, so the next experiment is who writes the list.** Both conditions
set beforehand hold: more saved with the list, no save after an exception, and neither model does worse.

**Sonnet: 12 of 12. Haiku: 9 of 19, and by session all, one of three, none, three of six.** Where Haiku did not
save, it had followed the instruction in the reply and not connected it with the list. One Haiku session with
seven second mentions and all seven on the list saved none. The list gives the small model the evidence; it does
not make it look.

**Without the list a second mention is almost never saved in the turn: 1 of 31.** Lower than first mentions in
experiments 5 and 6 (about five and seven in ten), for a plain reason: these are the instructions the models had
already let go once, in wording with even less to mark them as lasting. For such an instruction, saying it again
in a later session changes nothing unless something remembers the first time.

**Limits, as the plan said.** The list was complete, exact and 22 lines long for Haiku; a real one will be
shorter and partly wrong. No request here touched the topic of a listed line without asking for it again. One
run an arm.
