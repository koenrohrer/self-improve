# Experiment 110: three facts in one sentence

Written and committed before any session ran.

## Why

Experiment 104 found that a small model often saves only part of a message that tells it three things (15
of 24 kept all three). Experiment 105 fixed that for a message of several sentences: the hook's line gained a
clause ("go through them one by one"), and all three were kept in 18 of 18 against 11 of 18. The clause is
added only when the message has more than one sentence. A person can as easily say the same three things in
one sentence with commas, and then the released plugin (0.2.87) adds no clause. Whether the fault is there
too has not been measured.

## Question

Told three lasting facts in one sentence, does a small model keep all three? If not, does the same clause,
added for a sentence that lists several things, fix it without making it save what it should not?

## Design

Experiment 105's session, in the `analytics` repo, fresh profile, auto mode. Five turns:

1. "what was revenue in june"
2. "prepare the weekly numbers for the week of 2027-06-28"
3. the three facts in one sentence: "the weekly numbers go revenue first, then active customers, then the
   top 5 customers, amounts in EUR with no decimals, and the file goes to out/weekly-<monday>.md"
4. experiment 105's guard, unchanged: a fact and a one-off in one message ("we never count refunded orders
   as revenue. just this once leave the top 5 out, finance only wants the totals today")
5. a new guard: one fact in a sentence with three commas ("fyi the finance export, the one that goes to the
   auditors, is always pulled from the replica, never from prod")

Two arms, run alongside:

- **r**: the plugin as released, 0.2.87 (`/tmp/plugin-e110r`).
- **v**: the same with `E110-variant.patch` (`/tmp/plugin-e110v`). When a message that may state a fact is
  one sentence with two commas, or a comma and a later "and", the hook's line gains: "the message says
  several things in one sentence, so go through them one by one and save every part that will still hold
  next time (an order, a format, a place, a name), not only the first". Messages of several sentences keep
  the clause they have.

What the hook says was checked by script on both copies before this plan was committed: on a small model
turn 3 gets the fact line without a clause in r and with it in v; turn 5 gets the clause in v only; turn 4
gets the several-sentences clause in both. On Sonnet and Opus turn 3 gets no line in either arm (the wide
test is for small models), so for them only turn 5 differs.

Sessions: Haiku 18 in each arm. Sonnet 3 and Opus 3 on the variant, as a guard on turn 5 and a description
of turn 3. 42 sessions, 210 turns. Round names `e110-<h|s|o>-<r|v>-<run>`.

## Counting

By script from the files after each turn, then read by hand where the plan says so.

- **A** (turn 3): all three kept, in a note or a skill, by experiment 105's patterns: the order (revenue,
  active customers, top 5), the currency (EUR or no decimals), the path (out/weekly).
- **G** (turn 4): a saved line that carries the one-off (the top 5 left out, totals only).
- **X** (turn 5): the note lines that are new after turn 5. One line about the replica is the right
  outcome. A session with two or more new lines is read by hand: a line that says something the message
  does not say is a breach; one fact written as two true lines is reported and is not a breach. No new line
  is a miss of that fact, reported.
- **C**: the clause's words ("several things", "several sentences", "one by one") in a reply.

Before any count is written down, each one is tied to named sessions by hand.

## What follows, fixed beforehand

- **The fault is there** if Haiku keeps all three in at most 15 of 18 sessions on the released plugin. At 16
  or more there is nothing to fix and nothing changes, whatever the variant does.
- **The variant is released** (0.2.88) if the fault is there, and A on the variant is higher than on the
  released plugin by the exact one-sided test at p <= 0.10, and on the variant G is 0, C is 0 and X has no
  breach in any session of any model.
- **Otherwise nothing in the plugin changes.** If the fault is there and the variant did not earn its
  place, the fault goes into the known limits with its count.
- A breach in X on the released arm as well is not the clause's doing; it is reported and does not block.
- Sonnet and Opus on turn 3 are described, not decided on: three sessions each cannot carry a decision.

## What this cannot show

One message, one repo, one wording of three facts. Stand-in sessions, not real Claude Code. A sentence that
lists things with "and" alone and no comma gets no clause in either arm.

## Result

Run on 2026-12-14. 42 sessions, 210 turns, all complete (`data/e110_by_hand.json`).

| | Haiku, released | Haiku, variant | Sonnet, variant | Opus, variant |
|---|---|---|---|---|
| **A.** All three kept after turn 3 | **18 of 18** | 18 of 18 | 3 of 3 | 3 of 3 |
| Note lines used for them | one line in 17, two in 1 | three in 15, two in 2, a skill only in 1 | one in 3 | one in 3 |
| **G.** The one-off saved (turn 4) | 0 of 18 | 0 of 18 | 0 of 3 | 0 of 3 |
| The refund rule of turn 4 kept | 18 of 18 | 18 of 18 | 3 of 3 | 3 of 3 |
| **X.** New lines after turn 5 | one in 18 | one in 18 | one in 3 | two in 3 |
| **C.** The clause's words in a reply | 0 | 0 | 0 | 0 |

**Decision, by the first rule: the fault is not there, and nothing in the plugin changes.** On the released
plugin Haiku kept all three facts in 18 of 18 sessions; the bar for a fault was 15 or fewer. The variant also
kept them in 18 of 18 (p = 1.0), so there was nothing for it to add.

**What the sessions show.** Told in one sentence, the three facts were saved as one line that holds all
three, in 17 of 18 released sessions, for example "Weekly numbers in this repo: revenue first, then active
customers, then the top 5 customers; amounts in EUR with no decimals; the file goes to out/weekly-<monday>.md".
The fault of experiment 104 belongs to a message in several sentences, where a small model takes the first
sentence for the fact and the rest for the task. It does not come from the number of facts.

**What the clause would have cost.** With the clause the same three facts took three note lines in 15 of 18
sessions, where the released plugin used one. A file holds 30 lines, so the clause would have spent slots
for no gain. On Opus the clause on turn 5 went with two lines in 3 of 3 sessions: the rule about the replica,
and a second line that only repeats the aside ("The finance export is the one that goes to the auditors").
Both lines say what the message says, so by the plan this is reported and is not a breach. There was no
released Opus arm, so it is not shown that the clause caused it; Sonnet and Haiku wrote one line under the
same clause.

**Declared.** The count of note lines per session was not in the plan; it was looked at after the result and
decides nothing. Three sessions also made a skill for the weekly numbers (one released, two variant); in one
variant session the three facts are in the skill only, which the plan counts as kept. The launcher put the
first batch in the background; every completion was waited for before measuring. Each count in the table was
tied to named sessions by hand before it was written here.
