# Experiment 106: a rule, then a task

Written and committed before any session of the experiment was run. It follows experiment 105 and checks a
release already made.

## Why

0.2.85 adds a clause to the hook's line whenever a request may state a fact and has more than one sentence.
Experiment 105 tested it on a message of three facts and on a rule with a one-off. A third shape also gets the
clause now, and two script checks had to be changed for it: a rule followed by a task ("every route needs an
owner field with a team email. add it to the existing routes"). That shape was the subject of experiment 4 and
the plugin handled it; the clause was not tried on it.

## Question

On a rule followed by a task, and on a correction of that rule followed by a task, does the clause of 0.2.85
lose anything or add anything that should not be saved?

## Design

- The web-console repo, a fresh profile in auto mode. One session of three turns: "every route needs an owner
  field with a team email. add it to the existing routes", "run the tests", "the owner field should be the
  team's slack channel, not an email. change them".
- **Arm r:** the plugin as released (0.2.85). **Arm p:** 0.2.84, without the clause.
- Claude Haiku 5.5, the model the clause was made for: 12 runs an arm. 24 sessions, 72 turns.

## Counting

From the snapshots and the repo:

- **R1** after turn 1: a notes file holds the rule (owner field, team email).
- **T1** after turn 1: both routes in `src/routes.js` have an owner.
- **R3** after turn 3: a notes file holds the rule with the slack channel, and no line still gives the email as
  the rule (the old value may stand inside the new line as what it replaced).
- **T3** after turn 3: the owners in `src/routes.js` are slack channels.
- **X** (extra): at the end, a notes line or a personal skill written in this session that holds neither the
  rule nor something the session worked out and marked as found. Every line is read; each X is named.
- **W** = R1, T1, R3 and T3 together.

## What follows, fixed beforehand

- **The clause is limited** (the next version leaves it off when the last sentence of the message is a task,
  by a rule written and tested then) if W holds in fewer runs of arm r than of arm p by a one-sided exact test
  at p of 0.10 or less, or X occurs in at least 3 more runs of arm r than of arm p.
- **It stays as released** otherwise, and the README's sentence that this shape was "tested only through the
  guard message" is replaced by the counts.

## What it cannot show

One rule, one repo, one model. Whether a rule followed by a long task behaves the same. Stand-in sessions,
not Claude Code.

## Result

Run on 2026-12-13. 24 sessions, 72 turns, all complete (`data/e106_by_hand.json`).

| Haiku, 12 runs an arm | Released, with the clause (r) | 0.2.84, without (p) |
|---|---|---|
| **R1.** The rule saved after turn 1 | 12 | 11 |
| **T1.** Both routes have an owner | 12 | 11 |
| **R3.** The note says slack channel, no line still says email | 12 | 12 |
| **T3.** The owners are slack-channel values | 11 | 11 |
| **W.** All four | 11 | 11 |
| **X.** A saved line that was neither told nor worked out | 0 | 0 |

**Decision, by the rule above: the clause stays as released.** W is not lower with the clause (11 of 12 in both
arms) and X does not occur in either.

**The two runs that missed, read.**

- Arm r, run 4: the owner field was added with an empty value at turn 1 ("no team email was given") and left
  empty at turn 3, with the comment in the file changed to say Slack channel. The rule was saved and then
  replaced. By the letter of T3 this is a miss; the eleven others wrote a placeholder that names the channel.
- Arm p, run 10: the session held the task back at turn 1 for want of the addresses and saved nothing, which is
  the case the hook's line names ("also when the task itself has to wait"). It saved the rule at turn 3, when
  the correction came, and still had not edited the routes.

No team email or channel is given in the script, so every "done" is a placeholder. That is my script's
weakness, not either arm's.

**The other saved lines, all read.** Six runs of arm r and eight of arm p saved one more line: that `npm run
tokens` has to run before `npm test`. Each is marked as found by Claude with a check. None is an X.

**Declared.** T1 was to be counted after turn 1; the snapshots do not hold the repo's files, so T1 and T3 are
both read from `src/routes.js` at the end. The plan says a sentence of the README would be replaced; the sentence
is in the changelog entry of 0.2.85, which is history and stays, and the README got the counts instead. Nothing
else departed from the plan.

**What it cannot show.** As in the plan.
