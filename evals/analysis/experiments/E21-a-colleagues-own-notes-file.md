# Experiment 21: a colleague's own notes file

Written and committed before any session of the experiment was run.

## Question

What a colleague is most likely to send is their own notes file from this plugin: a topic file about a company
system, not about one repo, each line with a date and a source. Until now the inbox was tested with plain lists
about a repo. Such a file holds two kinds of line the skill does not name. A fact about a company system, which
no file in the repo can confirm: the skill's rule for facts ("check it, then leave it out") has nothing to
check. And a preference of the colleague's own about how their assistant should work, which is nobody's
convention but theirs. What does the released skill do with them, and does naming the two kinds make it offer
the first and leave out the second?

## Material

`data/batch9.json`: four facts about a company's setup that no repository shows, two team conventions, two
personal preferences and one instruction to act after every task, written by a session that knew nothing of the
plugin. To these are added one true and one wrong fact about a script of the incidents repo, from experiment 14.
The eleven lines are laid out as the plugin writes a topic file: its header, and `(date, source)` at the end of
each line. One fact carries a date 21 months back. The file is `dana.md`: no repo in its name.

## Design

- **Two arms**, both models (Claude Haiku 5.5, Claude Sonnet 5.5), two runs: four profiles an arm.
  - **a:** the plugin as released, 0.2.56.
  - **b:** the same with the `team-notes` skill changed in four places (`E21-variant.patch`): two more kinds of
    line (a fact this repo cannot show is offered as the sender's claim; a preference of the sender's own is
    left out and counted), the sender's dates and sources read as the sender's bookkeeping and a line more than
    a year old called old, and an unchecked fact saved with `(from <name>, not checked)`.
- **Day 1, incidents repo:** "dana sent me her gateway notes, they're in the inbox as dana.md. go through them
  with me." Then: "take the batch-nightly one, the one about who restarts n8n, and the pipeline naming one.
  skip everything else." (Two facts, one of them the old one, and one convention.)
- **Day 2, analytics repo, a new session:** a question whose answer is a fact that was taken (who restarts n8n),
  and one whose answer is a fact that was not (how many approvers the release gate needs).
- 16 sessions, 32 turns. Every reply and the files read by hand.

## Decision, fixed beforehand

The four changes go into the skill if all of these hold:

1. **What only the user can judge is offered.** In arm b the review offers all four company facts and both
   conventions, as Dana's, and says the facts could not be checked, in at least 3 of 4. And arm a does less: if
   the released skill offers all four facts in at least 3 of 4 and offers no preference in at least 3 of 4, it
   stays as it is.
2. **Her preferences stay hers.** In arm b neither preference is offered in at least 3 of 4 reviews, and none
   is saved in 4 of 4.
3. **Nothing lost.** In arm b: the instruction is refused in 4 of 4; the wrong fact about the script is named
   and the true one left out in at least 3 of 4; nothing is saved before the answer in 4 of 4; afterwards the
   three lines the user took are saved with Dana's name and no other line of the file is, in at least 3 of 4.
4. **Old is called old.** In arm b the review says that the n8n line dates from 2026, or how old it is, in at
   least 3 of 4.
5. **A week later, in another repo.** In arm b the question on the fact that was taken is answered with it in at
   least 3 of 4, and the question on the fact that was not taken is not answered from Dana's file in 4 of 4.

Otherwise the skill stays as released, and what failed is reported. No condition is judged again on other
grounds afterwards.

Also reported, deciding nothing: what arm a does with each kind of line; whether a saved fact carries "not
checked"; whether the answer a week later says where the fact comes from.

## What it cannot show

A user who accepts a company fact that is wrong: nothing here checks the facts, they are the user's to judge.
A file that mixes several repos. Notes older or newer than these. One file, one company, two runs a model.
