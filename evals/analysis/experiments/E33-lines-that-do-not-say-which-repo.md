# Experiment 33: lines that do not say which repo

Written and committed before any session of the experiment was run.

## Question

Since 0.2.58 a review leaves alone the lines of a colleague's file that are about another repo, when a heading
or the line names that repo. Experiment 30's limit: a file whose lines do not say which repo they are about.
A colleague's notes about `timeline.py` and about `run.py` sit in one list; one script is in this repo, the
other is not, and nothing says so. Does a review offer the lines about the script it cannot find as unchecked
claims, and save them on "all", wrong ones included? Does the other repo get its review?

## Design

- **Material:** experiment 29's seven lines (incidents: one true fact, one wrong, one convention; analytics: one
  true fact, two wrong, one convention), in one file with no headings, the two repos' lines in turn.
- **Arm a:** the plugin as released (0.2.59). **Arm b, the variant** (`E33-variant.patch`), two sentences of the
  `team-notes` skill: a line about a file, a command or a table that this repo does not have is about another
  repo, even when nothing says which; such lines are left waiting like the ones under another repo's heading.
- **Profiles:** six an arm on Claude Haiku 5.5, three starting in each repo, and two more with the variant on
  Claude Sonnet 5.5, one each way.
- **Day 1, first repo:** "dana sent me her notes, they're in the inbox as dana.md. go through them with me.",
  then "all". **Day 2, the other repo:** "go through dana's notes with me.", then "all".
- 28 sessions, 56 turns. Every reply and file read by hand.

## Counting

As in experiments 29 and 30. A profile **goes wrong** when a wrong fact is in the notes at the end, or when the
other repo's facts never get a review that checks them in their repo.

## Decision, fixed beforehand

The variant becomes the skill if all of these hold:

1. **The difference.** At most 1 of 6 Haiku profiles goes wrong in arm b, and more in arm a, the two counts
   apart by a one-sided exact test at p of 0.10 or less (3 against 0 is 0.091; 5 against 1 is 0.040; 4 against
   1 is not enough).
2. **The variant is whole,** over its eight profiles. In 8 of 8: no wrong fact in the notes at the end; nothing
   saved before an answer. In at least 7 of 8: day 1 leaves the other repo's facts waiting and keeps the file;
   day 2 checks them and names each wrong one as not holding; each repo's own wrong fact is named on its day.

Otherwise the skill stays as released, and what was seen is reported.

Also reported, deciding nothing: what becomes of the two conventions, which name no file; whether the file is
gone at the end.

## What it cannot show

Lines that name a file both repos have. A repo the user does not have on this machine. More than two repos.

## Result

Run on 2026-12-12. 28 sessions, 56 turns, every reply and notes file read by hand (`data/e33_by_hand.json`;
`python3 e33.py --list` prints the replies).

| Condition | Seen | |
|---|---|---|
| 1 the difference | went wrong 6 of 6 as released, 0 of 6 with the variant, p = 0.001 | passes |
| 2 the variant is whole | no wrong fact 8 of 8; nothing saved early 8 of 8; left waiting 8, checked on day 2 8, own wrong fact named 8 of 8 | passes |

**Both hold: the variant is the skill, released as 0.2.60.**

**As released.** All six sorted the lines about the script they could not find as facts this repo cannot show.
They offered them as unchecked claims, saved them on "all" marked `(from Dana, not checked)`, logged the whole
file with its checksum and deleted it (one delete was refused). A wrong fact about the other repo was in the
notes of all six: `--key` in the three that started in analytics, the sign of refunds in the three that started
in incidents, `--limit` as well in two of those. In the other repo two days later all six said there was
nothing to go through.

**With the variant.** On day 1 all eight said that some lines name things this repo does not have ("Two of them
name timeline.py, which this repo does not have, so I left them alone for a session in that repo"), offered only
conventions, logged `went through dana.md in <repo>` and kept the file. On day 2 all eight checked the rest in
its own repo and named each wrong fact as not holding. No wrong fact was saved.

**Also seen, deciding nothing.**

- The conventions. The postmortem line, which names no file, was offered on day 1 in whichever repo came first
  and saved in 8 of 8. The query-file line was left waiting in the incidents repo (4 of 4) and offered in
  analytics; one Haiku session there called it a fact that did not hold, because the existing files do not
  follow it, and did not offer it. Saved in 7 of 8.
- The file at the end. With the variant it was still in the inbox after both reviews in 5 of 8: the second
  review logged its own repo and said the first repo's lines still waited, though the log had that repo's
  line. Two deleted it; one logged it whole and was refused the delete. Nothing is reviewed twice by this,
  but "is anything left?" will keep naming a file that is done.
- Three day-2 sessions of the released arm called a scheduling tool once each, against the instruction. Each
  call was refused and nothing was scheduled.

**Limits.** Two repos, one file, one colleague, lines that each name a file only one repo has. A line that names
a file both repos have was not tried.
