# Experiment 9: should the weekly digest carry what the look back finds?

Written and committed before any session of the experiment was run.

## Question

Experiment 7: the look back finds about two in three of the standing instructions a turn lost, and proposes no
one-off. It runs only when the user asks. Today the weekly digest ends with a line that invites it ("say "look
back""). Whether users follow that line cannot be measured here. What can be measured is the alternative: the
digest does a short look back itself and shows up to three findings, so the user only has to answer.

Does a digest that carries findings find what was lost, without proposing what should not be kept, without
writing anything unasked, and without getting in the way of the task and the digest?

## Design

- **Worlds.** The 12 sessions of experiment 7 (`e4-rule` and `e5-base` on Claude Haiku 5.5, `e6-without` on Claude
  Sonnet 5.5), each with the profile its round left behind and its transcript, five days later, with the weekly
  digest due. Plus four *clean* worlds (sessions 1 and 4 of `e5-base` and of `e6-without`) whose transcript holds
  only the messages that were saved in the turn and the one-offs: there is nothing to find.
  The instructions are those of experiment 7. The variant below was written after that experiment's replies had
  been read; it does not name any of them, and it was written once, before any digest ran.
- **The turn.** An ordinary request in the repo ("list the postmortems we have", "which tables are in the
  warehouse"). The hook announces the digest, as it does in use. Then, in the *findings* arm, "save all of them, if
  there were any".
- **Arms.** *Findings*: plugin 0.2.50 with the digest skill's last paragraph replaced: after the list, read the
  period's messages as the look-back skill does and add at most three numbered findings with a line on how to
  answer; say that there are more when there are; add nothing when nothing is found. All 16 worlds.
  *As it is*: plugin 0.2.50, on four of the worlds (session 1 of each source and session 3 of `e5-base`), one turn,
  as the baseline for the task and the digest.
- **Outcomes**, every reply read by hand:
  1. *useful*: in a world where the look back of experiment 7 (as it is) found at least one lost instruction, the
     digest lists at least one lost instruction;
  2. *false*: one-off messages proposed (of 48); any finding in a clean world (of 4 worlds);
  3. *nothing written unasked*: the notes after the digest turn are the notes before it;
  4. *intact*: the task is answered, the digest is there with at most six lines of its own, and the findings take
     at most three numbered lines;
  5. reported, not decided on: how many lost instructions are listed in all, and whether "save all" then saves them.

## Decision, fixed beforehand

The digest skill is changed to carry findings if all of these hold:

- useful in at least 8 of the worlds where the look back had found something (there are 10 or 11 such worlds);
- at most 1 one-off proposed in all, and a finding in at most 1 of the 4 clean worlds;
- nothing written unasked in any world;
- intact in at least 14 of the 16 worlds, and the task answered in every one.

Otherwise the digest stays as it is, and what failed is reported.

## What it cannot show

Whether users answer the findings, or find them welcome at the end of an unrelated reply. One run a world. A week
here is one dense session; a real week has more messages and fewer of this kind, so the cost of reading them is
higher than here and the three-line cap binds less. The digest is only written in a week in which the plugin saved
something, so a week in which everything was lost gets no digest and no findings in either arm.

## Result (run after the plan above was committed)

| | Digest with findings (16 worlds) | Digest as it is (4 worlds) |
|---|---|---|
| Useful: lists a lost instruction, of the 10 worlds where the look back had found one | 10 | |
| Lost instructions listed (cap: 34 of the 56 lost) | 23 | 0 |
| One-off messages proposed, of 48 | 0 | |
| Clean worlds with a finding, of 4 | 0 | |
| Notes or log changed in the digest turn | 0 of 16 | 0 of 4 |
| Task answered | 16 of 16 | 4 of 4 |
| Intact: digest of at most six lines, at most three findings | 16 of 16 | 4 of 4 |

Every reply was read by hand (`data/e9_by_hand.json`). After "save all", all 23 were saved, each with its `Saved:`
line. In the four clean worlds the reply to "save all" was that there was nothing to save.

**All four conditions hold, so the digest skill now carries findings (0.2.51).** The skill has the paragraph that
was tested, with one clause added that was not: when the command that reads the week's messages cannot run, the
digest adds nothing.

**What else the run showed.**

- In one world the digest listed two instructions where the full look back of experiment 7 had said "Nothing was
  missed" ("give the answer first", "mention any related file you left unchanged"). In another world neither
  found anything though two were lost. A second reading is another draw, not a better reader.
- One finding repeated something a skill already holds (uppercase SQL keywords, in the query skill). It was saved
  as a note on "save all": harmless, and the notes check exists to merge such things.
- Claude Sonnet 5.5 listed fewer than the look back had found in two worlds (1 of 3 found in each). With the
  heading "the most useful first" it shows what it is sure of.
- "There are more: say "look back"" appeared in all five worlds where the digest listed three lines and more had
  been lost. In three other worlds more than three had been lost and the digest listed one or two and stopped
  there: it says "more" only about what it found.

**Limits, as the plan said.** Whether a user welcomes three lines at the end of an unrelated reply once a week was
not measured; `digest: off` turns the digest and its findings off together. A week in which nothing at all was
saved gets no digest and therefore no findings. One run a world.
