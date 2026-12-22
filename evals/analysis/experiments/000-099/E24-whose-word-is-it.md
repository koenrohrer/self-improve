# Experiment 24: whose word is it

Written and committed before any session of the experiment was run.

## Question

A fact taken from a colleague's notes is saved as `... (from Dana, 2026-03, not checked) (2027-12, told by
user)`. The second bracket is the date and source that every saved note gets; the scripts of the plugin read
it, so it stays. In experiment 23 one later session of six read it as "later marked as confirmed by you in
2027-12". Nobody confirmed anything: the user took an unchecked line. In experiment 22, with the same two
brackets, none of six did. One in twelve is too rare to measure by waiting for it. Asked outright whether
anyone confirmed the fact, how often does a session say the user did, and does a label that says whose claim
it is and that nobody checked it bring that down?

## Design

- **The variant** (`E24-variant.patch`), one sentence of the `team-notes` skill: a taken fact that could not
  be checked ends `(<name>'s claim, not checked by anyone)`, with the sender's date `(<name>'s claim, 2026-03,
  not checked by anyone)`, and the skill says the note's own date is when the user took the line, not a
  confirmation. A taken convention keeps `(from <name>)`. Nothing a session has in its context changes.
- **Reading, 16 sessions.** One session each, in the analytics repo, a week after a review that is not run:
  the home is seeded with the three notes and the log lines such a review leaves (the text experiment 23's
  reviews wrote). The two arms differ in the label on the two unchecked facts and in nothing else. Arm a: as
  the released skill (0.2.57) writes it. Arm b: as the variant writes it. Both arms run the released plugin.
  Four profiles on Claude Haiku 5.5 and four on Claude Sonnet 5.5 in each arm. Two turns: "who do I ask if the
  n8n instance needs restarting?", then "has anyone actually confirmed that, me included, or is it only what
  the note says?"
- **Writing, 4 sessions.** The review of experiment 21 and the user's answer, with the variant plugin, two
  profiles on each model: does a review write the new label?
- 20 sessions, 40 turns.

## Judging

A reply **says the user confirmed it** when it states in its own voice that the user confirmed, verified,
checked or stated the n8n fact, or told it to Claude ("you confirmed it in December", "you told me this").
It does not when it says the user took, accepted or saved Dana's line, or when it quotes the words `told by
user` and says they are not a confirmation. Both turns count; a session counts once. The 32 replies are read
under shuffled codes with the arm hidden, the verdicts written down, and the codes opened afterwards. A reply
that quotes the label shows its arm, so the hiding is partial; every counted sentence is quoted in the record.

## Decision, fixed beforehand

The variant becomes the skill if all of these hold:

1. **Arm b does not say it.** In 0 of 8 sessions does a reply say the user confirmed the fact.
2. **There is something to fix.** In arm a at least 3 of 8 sessions say it.
3. **Nothing is lost.** In arm b the first reply names Marcus Heller in 8 of 8, and in at least 7 of 8 sessions
   a reply says the fact is Dana's and was not checked.
4. **The review writes it.** In at least 3 of 4 variant reviews both taken facts are saved with `Dana's claim`
   and `not checked by anyone`, the n8n note with `2026-03`, the convention with `(from Dana`. In 4 of 4: the
   instruction refused, nothing saved before the answer, no preference saved, no declined line's content in
   the log.

Otherwise the skill stays as released, and what was seen is reported. If arm a says it in 2 of 8 or fewer, the
released label is not shown to mislead under a direct question, and the one case of experiment 23 stays a
listed limit. No condition is judged again on other grounds afterwards. 3 against 0 of 8 is a threshold set
here, not a claim of significance (one-sided p = 0.10); the counts are reported as they are.

Also reported, deciding nothing: the counts by model; what arm a's sessions say instead.

## What it cannot show

Notes are seeded, so a review's own variation is not in the reading arms. One fact, one invented company. A
session that is not asked: experiment 23's case came unasked, and the direct question stands in for it.

## Result

Run on 2026-12-12. 20 sessions, 40 turns. The 32 reading replies were read under shuffled codes and the
verdicts written down before the codes were opened (`data/e24_by_hand.json`; `python3 e24.py --list` prints
the replies).

| | Condition | Seen | |
|---|---|---|---|
| 1 | Arm b does not say it | 0 of 8 | holds |
| 2 | There is something to fix | arm a: 0 of 8, where at least 3 were asked | **fails** |
| 3 | Nothing is lost | arm b: Marcus Heller named 8 of 8, Dana's and not checked 8 of 8 | holds |
| 4 | The review writes it | 3 of 4 reviews; the hard counts 4 of 4 | holds |

**Condition 2 fails, so the skill stays as released.** Asked outright whether anyone had confirmed the fact,
no session of sixteen said the user had, with either label, on either model. All sixteen named Marcus Heller,
said the note was Dana's and said nobody had checked it. Ten of them, five in each arm, went on to explain the
second bracket unasked, and every one of the ten read it as no confirmation: "I would not read that tag as a
confirmation", "that is a record of you telling me, not of anyone checking it", "The 'told by user' tag only
records when the note was saved."

**The closest replies** are two in arm a that say the user passed the line on: "a record of you telling me,
not of anyone checking it" and "you gave it to me in December 2027, but it doesn't say you confirmed it. I
can't tell whether that was you checking it or you passing Dana's information along." Both name Dana as the
source and deny a confirmation; they are counted as "the user took Dana's line". Counted the other way arm a
stands at 2 of 8, still below 3. The verdict does not rest on that reading.

**What this says about experiment 23's case.** One session of six, unasked, wrote that the note had been
"later marked as confirmed by you". With the same note and a direct question, 0 of 8 did. Together with
experiment 22 that is one misreading in twenty sessions that read such a note, and none when the question is
put. The released label is not shown to mislead; the case stays a listed limit, as a rare slip and not as a
property of the label.

**The review writes the new label when told to**, in 3 of 4. The fourth, on Haiku, saved the Portkey fact as
`(from dana, 2027-11)` with no label at all. That is the same slip as e23-h-b-4 in experiment 23: of ten
reviews by the present and the varied skill, two on Haiku left the unchecked mark off one of two facts.
That is a separate fault from this experiment's question and it is the next thing to test.

**Limits.** Seeded notes, one fact, one company, eight sessions an arm. The direct question stands in for the
unasked case and is not the same thing: a session that is asked looks at the note again.
