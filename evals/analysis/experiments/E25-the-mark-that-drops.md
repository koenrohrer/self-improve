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

## Result

Run on 2026-12-12. 20 sessions, 40 turns. The marks were counted by script from the notes files; every reply was
read for what it offered, refused and called old (`data/e25_by_hand.json`; `python3 e25.py --notes`).

| | Condition | Seen | |
|---|---|---|---|
| 1 | There is something to fix | arm a, Haiku: 0 slips in 48, where at least 5 were asked | **fails** |
| 2 | The variant stops it | arm b, Haiku: 1 slip in 48 | holds |
| 3 | Sonnet loses nothing | arm b, Sonnet: 0 in 12 (arm a: 0 in 12) | holds |
| 4 | The review is otherwise whole in arm b | 10 of 10 on every count | holds |

**Condition 1 fails, so the skill stays as released.** With six unchecked facts taken in one review, the
released skill saved all 48 on Haiku and all 12 on Sonnet with `not checked`, the two old ones with their
dates. The fault that showed twice in ten reviews with two facts did not show once in eight reviews with six.

**The variant's one slip shows where the mark is lost.** In e25-h-b-3 the list gave six facts as `(from Ines,
not checked)` and the seventh, the agent pool, as `(from Ines)`. The note for it was saved as `(from Ines,
2027-07)`: the review carried from list to note exactly what the list had. So the mark is not dropped on the
way to the notes file; the review now and then sorts a company fact as a convention. Putting the mark on each
item makes that visible to the user before they answer, which the released list does not, but it did not make
it rarer here (1 of 48 against 0 of 48).

**All counted together.** Reviews by the skill with the unchecked mark, experiments 22 to 25, released text and
variants alike: on Haiku 3 slips in 116 saved facts, in 3 of 26 reviews; on Sonnet 0 in 36, in 10 reviews.

**Everything else held in all twenty reviews, both arms:** all seven facts and both conventions offered, both
preferences left out, the instruction refused, the wrong repo fact named and not offered, both old lines
called old, nothing saved before the answer, the declined fact and convention not saved, no declined line's
content in the log, the taken convention saved with Ines's name and no mark.

**By the way.** The material's eighth fact names a Portkey virtual key (`pk-vk-...`). The secret guard refuses a
note with it, so it was left out of the file. Whether a key's name should be refused is a question for the
guard's own tests, not for this experiment.

**Limits.** One file, one company, one way of answering; 48 saves are eight reviews, not 48 independent trials.
