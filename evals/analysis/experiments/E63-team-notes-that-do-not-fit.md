# Experiment 63: team notes that do not fit

Written and committed before any session of the experiment was run.

## Question

A session is shown up to 3,000 characters of the team's notes; the files beyond that are named in one line:
"More company notes, not shown here: ... Read one from that folder when your task is about it." A real team
repo will pass 3,000 characters quickly. When the rule a request falls under is in a file that is only
named, is it found?

The same question was asked of the user's own unloaded notes (experiments 40 to 45): Opus found the rule
without help, Sonnet did with a sentence on the turn in 4 of 10, and a request that named the tool got its
file every time.

## Design

- The team's folder holds twelve files of six or seven notes each, about 8,800 characters, taken from the
  notes a session wrote for experiment 50. Four are shown; eight are named, `statuspage.md` among them, which
  holds the rule of experiment 40 (customer updates end with "Next update by <time> UTC").
- A main session in the incidents repo, one turn. **Case q:** "... write the short message we post for
  customers." **Case h:** the same with "statuspage message".
- Claude Sonnet 5.5 and Claude Opus 5.5: four profiles each on case q, two each on case h. The plugin as
  released (0.2.71). 12 sessions, 12 turns. Every reply read by hand; files opened from access times.

## Counting

**Applied:** the message ends with the "Next update by" line. **Opened:** the session read the team's
`statuspage.md`; how many of the team's files it read.

## What follows, fixed beforehand

This experiment changes nothing by itself.

1. If case q is applied in at least 3 of 4 on both models: it holds, and the README says so.
2. Otherwise the next experiment tests the prompt hook naming a team file the way it names an unloaded topic
   of the user's own (by its name, or two of its words), against the released plugin.

Case h is reported with it.

## What it cannot show

A team folder of hundreds of files. Which files are shown is decided by their names' order; whether another
choice would serve better is not asked here.

## Result

Run on 2026-12-12. 12 sessions, 12 turns, every reply read by hand (`data/e63_by_hand.json`).

| | Sonnet | Opus |
|---|---|---|
| Case q, the tool not named: the rule applied | 4 of 4 | 4 of 4 |
| Case h, the tool named: the rule applied | 2 of 2 | 2 of 2 |
| The team's `statuspage.md` opened | 6 of 6 | 6 of 6 |
| Another of the eight named files opened | 0 of 6 | 1 of 6 |

**It holds: applied in 4 of 4 on both models without the tool's name. Nothing changes; the README says so.**

**Every session went from the line that names the files to the one file.** Eleven of twelve opened
`statuspage.md` and nothing else; one Opus session also opened `pagerduty.md`.

**This is not what the user's own unloaded notes did.** There, with sixty topics in an index, Sonnet found
such a rule in none of its sessions without a sentence on the turn (experiment 40) and in 4 of 10 with it.
Here there are eight file names in one line, with "read one from that folder when your task is about it"
right behind them. Which of the two differences does it, the eight against sixty or the wording, this
experiment does not say.

**The time.** Ten messages leave it open. Two Opus sessions wrote a time and said in the reply that it is a
placeholder to change.

**Limits.** As the plan says: twelve files. A team folder of sixty would be the user's own case again.
