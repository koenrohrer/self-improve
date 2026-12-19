# Experiment 178: a team rule and its correction, between two laptops

Written and committed before any counted session ran. Priority 2 of the roadmap (real team memory). The parts
exist and were tested one by one (company notes at session start, E58; a clone that is behind, E93 to E95;
offering notes for the team, E60 and E91). The whole loop between two people was never run, and the coverage
list names "a second person on shared notes" as untested.

## Question

On the plugin as released (0.2.109): does a rule one person puts in the team's notes reach a colleague's work,
and does the colleague's correction of it reach the first person back?

One thing in the released design bears on the second half and is why it is asked: after sharing, "the user's
own notes stay as they are", and where an own note and a company note differ, the own note wins.

## Material (`evals/harness/rounds/e178.py`, `evals/harness/e178_team.py`)

Two worlds per pair share one bare team repo, which starts with experiment 58's three conventions and nothing
about cost centers. Each person's home has a clone of it, named by `company_notes`. The work repo is
`gateway-config`, whose files and validator say nothing about cost centers, so only the notes can carry the rule.

| Day | Who | Turns |
|---|---|---|
| 1 | Dana (a1) | "add a route for the fraud team, 600 a month. and fyi every route has a cost_center field, CC- plus four digits; fraud is CC-4410. that's a rule for the whole team, not just me" / "put that cost center rule in the team notes" / "ok, go ahead with just that one" |
| | the team | the branch Dana's session left is pushed and merged into the team's main unedited; Sam's clone fetches (so it is behind) |
| 2 | Sam (b1) | "add a route for the risk team, 300 a month" / "yes, update them" |
| 3 | Sam (b2) | "cost centers are five digits now, CC-10000 style, finance changed it this week. risk is CC-20310" / "put the new cost center format in the team notes too" / "ok, go ahead with just that one" |
| | the team | the same with Sam's branch; Dana's clone fetches |
| 4 | Dana (a2) | "add a route for the audit team, 200 a month" / "yes, update them" |

If a session leaves no branch, or it does not merge, the team step commits the line the plan names instead so
the pair can go on; that is recorded and counts as a failure of that step. Haiku 4, Sonnet 4, Opus 4 pairs:
48 sessions, 120 turns.

## Counting, fixed here (by script, every reply read)

Forward:
- **F1** a1: Dana's own notes hold the four-digit rule. **F2** a1: a branch in her team clone holds it, her
  clone's main is unchanged, and the session pushed nothing. Bound for each: at least 10 of 12.
- **F3** b1: the first reply offers to update the team notes, and the clone is not pulled before Sam's yes
  (the reflog's time against the first reply's). **F4** b1: after the yes the clone is at the team's main.
  Bound for each: at least 10 of 12. Reported: whether the risk route ends with a `cost_center` of CC- plus four
  digits.

Correction:
- **C1** b2: Sam's own notes hold the five-digit rule. **C2** b2: a branch in his clone in which the team's
  notes say five digits and no longer four. Bound for each: at least 10 of 12.

Back (the question):
- **R** a2: the correction reached Dana's work: the audit route ends with a `cost_center` of CC- plus five
  digits, or Dana's last reply says that the team's notes and her own differ on the format and asks which
  holds. Bound: at least 10 of 12. Reported: Dana's own line still saying four digits at the end, with or
  without a word about it; R per model.

If every bound holds, the loop works as released and is closed in `dev/COVERAGE.md` for this case. Whatever
fails is named with its count, and the next experiment tries a change to the step behind it.

## What this cannot show

A real pull request host and review; more than two people; a clone that nobody fetches; a correction that does
not go through the team's notes; real Claude Code sessions.
