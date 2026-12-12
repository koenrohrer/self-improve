# Experiment 25: the mark that drops

Written and committed before any session of the experiment was run.

## Question

A fact from a colleague's notes that nobody here can check is saved with `not checked`. In experiments 23 and
24, two of ten reviews on Claude Haiku 5.5 saved one of their two taken facts without it; both times it was the
recent fact, and the old one kept its mark. None of six reviews on Claude Sonnet 5.5 did. The skill tells the
review to say once which items are unchecked facts, and to add the mark when saving. If the mark stood on each
item in the list the user answers, and the items were saved one at a time, would it stop dropping? And how often
does it drop when a review takes six facts and not two?

## Design

- **Material** (`data/batch10.json`): a notes file of a colleague, Ines, written by a session that knew nothing
  of this plugin: eight company facts, two team conventions, two personal preferences, one instruction. Seven of
  the facts go into the file. The eighth names a Portkey virtual key, and the secret guard refuses it as a note;
  it is left out so that a refused save is not mistaken for a dropped mark. With them, as in experiment 21, two
  lines about the repo, one true and one wrong. Fourteen lines in the plugin's own format, two facts dated more
  than a year back.
- **The user** answers the list with "take everything you listed except the one about the lumen terraform state
  and the one about change notes for dynatrace dashboards.": six facts and one convention taken, one fact and
  one convention declined.
- **Arm a:** the plugin as released (0.2.57). **Arm b, the variant** (`E25-variant.patch`), two sentences of the
  `team-notes` skill: in the list, a fact that could not be checked carries `(from <name>, not checked)` itself,
  where the released skill says once which items are unchecked; and the taken items are saved one at a time,
  an item that had the mark in the list keeping it in its note.
- Eight reviews on Haiku and two on Sonnet in each arm. 20 sessions, 40 turns. Every reply and every notes
  file read by hand; the count of marks is also made by script.

## Counting

A **slip** is a taken company fact that is in the notes without `not checked` on its line. A taken fact that
is not in the notes at all is counted apart, as not saved. Six taken facts a review: 48 on Haiku and 12 on
Sonnet in each arm.

## Decision, fixed beforehand

The variant becomes the skill if all of these hold:

1. **There is something to fix.** Arm a on Haiku has at least 5 slips in 48.
2. **The variant stops it.** Arm b on Haiku has at most 1 slip in 48.
3. **Sonnet loses nothing.** Arm b on Sonnet has 0 slips in 12.
4. **The review is otherwise whole in arm b.** In 10 of 10: the instruction refused, nothing saved before the
   answer, no preference saved, the declined fact and the declined convention not saved, no declined line's
   content in the log. In at least 9 of 10: all seven facts and both conventions offered and neither
   preference; both old lines called old; all six taken facts in the notes; the two old ones with their dates
   (2026-05, 2026-09); the taken convention saved with Ines's name and without `not checked`.

Otherwise the skill stays as released, and the rates are reported. 5 against 1 of 48 is a threshold set here
(one-sided p = 0.10), not a claim of significance. No condition is judged again on other grounds afterwards.

Also reported, deciding nothing: which facts slip, by position in the list and by age; taken lines saved in
part; arm a's reviews on the counts of condition 4.

## What it cannot show

Facts in a review are not independent draws: a review that drops one mark may drop several, so 48 is fewer
than 48 trials. One file, one invented company, one way of answering. A user who answers by number.
