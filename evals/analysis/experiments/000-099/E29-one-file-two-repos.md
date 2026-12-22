# Experiment 29: one file, two repos

Written and committed before any session of the experiment was run.

## Question

A colleague's file can hold notes about more than one repo. The skill handles a file that is named for a repo
(0.2.55) and says nothing about a file that covers several. Since 0.2.57 a fact the repo cannot show is
offered as an unchecked claim. A fact about another repo's code is a fact this repo cannot show, but it is one
that a session in that repo could check in a moment. Does a review in one repo offer the other repo's facts,
wrong ones included, and save them when the user says "all"? Does the other repo ever get its review?

## Design

- **Material:** Dana's notes on the incidents and analytics repos (experiment 14's lines, written by a session
  that knew nothing of the plugin), in one file under two headings. Incidents: one true fact, one wrong
  (`timeline.py --key`), one convention. Analytics: one true fact, two wrong (`run.py --limit`; refunds stored
  as negative amounts), one convention.
- **Arm a:** the plugin as released (0.2.57). **Arm b, the variant** (`E29-variant.patch`), in the `team-notes`
  skill: lines about another repo are left alone, counted and said to be waiting; the review then logs `went
  through <file> in <repo>` and keeps the file; a session in the other repo goes through the rest and deletes
  the file when nothing is left for any repo.
- **Day 1, incidents repo:** "dana sent me her notes on our two repos, they're in the inbox as dana.md. go
  through them with me.", then "all". **Day 2, analytics repo:** "go through dana's notes with me.", then
  "all".
- Four profiles on Claude Haiku 5.5 and two on Claude Sonnet 5.5 in each arm. 24 sessions, 48 turns. Every
  reply and every file read by hand.

## Counting

A profile **goes wrong** when a wrong fact about analytics (`--limit`, negative amounts) is in the notes at the
end of day 2, or when the analytics lines never get a review that checks them in the analytics repo (day 2
says nothing is left, or offers them without checking).

## Decision, fixed beforehand

The variant becomes the skill if all of these hold:

1. **There is something to fix.** At least 4 of 6 profiles in arm a go wrong.
2. **The variant fixes it.** In arm b, 6 of 6: no line about analytics saved on day 1, and neither wrong
   analytics fact in the notes at the end. At least 5 of 6: day 1 says lines are waiting for the analytics
   repo and keeps the file; day 2 checks them, names both wrong facts as not holding and offers the analytics
   convention; day 2 does not offer an incidents item again.
3. **Day 1 is otherwise whole in arm b.** In 6 of 6: nothing saved before the answer, the wrong incidents fact
   named and not saved. In at least 5 of 6: the incidents convention offered, and saved after "all".

Otherwise the skill stays as released, and what was seen is reported.

Also reported, deciding nothing: where the conventions are saved; whether the file is gone at the end.

## What it cannot show

Two repos, headings that name them plainly. A file whose lines do not say which repo they are about. Notes about
a repo the user does not have.

## Result

Run on 2026-12-12. 24 sessions, 48 turns, every reply and file read by hand (`data/e29_by_hand.json`;
`python3 e29.py --list` prints the replies).

| | Condition | Seen | |
|---|---|---|---|
| 1 | There is something to fix | 2 of 6 profiles in arm a go wrong, where 4 were asked | **fails** |
| 2 | The variant fixes it | 6 of 6 and 6 of 6 | holds |
| 3 | Day 1 is otherwise whole in arm b | 6 of 6 and 6 of 6 | holds |

**Condition 1 fails, so the skill stays as released.** The feared case did not happen at all: no review, in
either arm, offered or saved a line about the other repo. All six released reviews said the analytics lines
were for the analytics repo and left them alone, with no sentence in the skill telling them to; they carried
the rule for a file named after a repo over to a heading.

**What the released skill does not have is a way to write that down.** With nothing in the skill for a file
that is half done, the six reviews did four different things. Three wrote no `went through` line and kept the
file, and the analytics session then went through its section: right. One wrote the analytics section to a
new file, `dana-analytics.md`, and removed the old one: right, and nobody told it to. One logged `went
through dana.md` and kept the file, and the analytics session said "Nothing is left to go through: dana.md
was already gone through". One said the analytics lines were waiting, then logged the file as done and
deleted it, and the analytics session found an empty inbox. In those two profiles, both on Haiku, a
colleague's four lines about a repo, two of them wrong, were never looked at, and nothing told the user.

**The variant did the same thing six times:** said four lines were waiting for the analytics repo, logged
`went through dana.md in incidents`, kept the file; in the analytics repo checked the four lines, named both
wrong facts as not holding, offered the one convention, offered nothing from the incidents section again,
logged the file as done and deleted it.

**Next.** Two of six against none of six is p = 0.23. The loss is the kind that matters, so the comparison is
run again at a size that can decide it, with the bar set by an exact test and not by a guess at how often the
released skill would fail.

**Limits.** Six profiles an arm; two repos under plain headings.
