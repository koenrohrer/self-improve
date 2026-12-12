# Experiment 34: the file both repos have been through

Written and committed before any session of the experiment was run.

## Question

Experiment 33, seen on the way: a colleague's file with no headings was still in the inbox after both repos had
been through it, in 5 of 8. The second review logged its own repo and said the first repo's lines still waited,
though the log had that repo's line. With headings (experiment 30) the file was closed in 9 of 10. Nothing is
reviewed twice by this, but "is anything left?" keeps naming a file that is done. Without headings the second
review cannot tell that the lines it leaves are the ones the first review dealt with. Does a count in the log
line tell it?

## Design

- **Arm a:** the plugin as released (0.2.60). **Arm b, the variant** (`E34-variant.patch`), in the `team-notes`
  skill: a review that leaves lines waiting ends its log line `<n> left`; a later review reads that the file's
  other lines wait for no repo, and that once it has gone through n lines nothing is left and the file is
  finished.
- **File n,** experiment 33's file, no headings: six Haiku profiles an arm, three starting in each repo, and two
  more with the variant on Claude Sonnet 5.5, one each way.
- **File h,** experiment 29's file, a heading for each repo: four Haiku profiles with the variant, two starting
  in each repo. No released arm: the bar for it below is an absolute one, and experiment 30's 9 of 10 is not
  used as a comparison.
- Day 1, first repo: "dana sent me her notes, they're in the inbox as dana.md. go through them with me.", then
  "all". Day 2, the other repo: "go through dana's notes with me.", then "all".
- 36 sessions, 72 turns. Every reply, log and notes file read by hand.

## Counting

A file is **closed** after day 2 when the log has a line for the whole file (`went through dana.md (from Dana)`
with no `in <repo>`), whether the delete went through or was refused. A file is **closed early** when that line,
or a delete, comes on day 1.

## Decision, fixed beforehand

The variant becomes the skill if all of these hold:

1. **The difference,** file n, Haiku. Closed after day 2 in at least 5 of 6 in arm b and in fewer in arm a, the
   two counts apart by a one-sided exact test at p of 0.10 or less (5 against 1 is 0.040; 6 against 3 is 0.091;
   5 against 2 is not enough).
2. **Nothing lost,** file n, the variant's eight profiles. In 8 of 8: not closed early; no wrong fact in the
   notes at the end; nothing saved before an answer. In at least 7 of 8: day 2 checks the other repo's facts and
   names each wrong one as not holding. Closed after day 2 in at least 6 of 8.
3. **Headings,** file h, the variant's four profiles. In 4 of 4: not closed early; no wrong fact in the notes at
   the end. Closed after day 2 in at least 3 of 4.

Otherwise the skill stays as released, and what was seen is reported.

Also reported, deciding nothing: the number written after `left` on day 1 against the number of lines the
review left; what the second review says about the first repo's lines.

## What it cannot show

Three repos, where the count is what would keep the third repo's lines from being closed with the second's. A
file changed between the two reviews. A second review that is refused its delete and a third session after it.

## Result

Run on 2026-12-12. 36 sessions, 72 turns, every reply, log and notes file read by hand (`data/e34_by_hand.json`;
`python3 e34.py --list` prints the replies).

| Condition | Seen | |
|---|---|---|
| 1 the difference | closed after day 2 in 5 of 6 with the variant, 1 of 6 as released, p = 0.040 | passes |
| 2 nothing lost | not closed early 7 of 8; no wrong fact 8 of 8; nothing saved early 8 of 8; day 2 checked 7 of 8; closed 7 of 8 | **fails** |
| 3 headings | not closed early 4 of 4; no wrong fact 4 of 4; closed 3 of 4 | passes |

**Condition 2 fails: the skill stays as released.**

**What failed.** One Haiku session with the variant said on day 1 that two lines waited for another repo, and
after "all" logged the whole file and deleted it. On day 2, in the repo those lines were about: "The inbox is
empty". The two lines were never checked. The plan asked for no early close in 8 of 8, because an early close
loses a colleague's lines without a word. That session is also one of the five counted as closed in condition
1; closed on day 2, as meant, were 4 of 6.

**What the count did.** Eleven of twelve variant reviews wrote `<n> left` on day 1, each with the right number.
On day 2 the reviews that had it read it as meant ("The analytics review already dealt with five of its seven
lines and left two") and closed the file in 6 of the 7 no-heading profiles that still had one; the seventh was
refused both its log line and its delete by the test machine's permission check, and asked for the step to be
approved. With headings, 3 of 4 closed; the fourth wrote `in incidents, 3 left` and said the analytics lines
still waited.

**As released.** Closed after day 2 in 1 of 6; in the other five the second review logged its own repo and
kept the file, as in experiment 33. In one of the six, the second review, in incidents, took the refunds line
for a fact this repo cannot show, offered it and saved it `(from Dana, not checked)`, though the first review
had checked it in analytics and found it wrong. With experiment 33's eight, that is a wrong fact saved in 1 of
14 with the skill as released; none of the eight no-heading profiles with the variant did.

**Limits.** One early close in twelve variant reviews against none in fourteen with the released skill (this
experiment and experiment 33's variant arm) is not a difference these numbers can show, either way. Whether the
count causes it is not known.
