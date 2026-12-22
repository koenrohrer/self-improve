# Experiment 53: a proposal nobody answers

Written and committed before any session of the experiment was run.

## Question

A new user is in ask mode until they answer the welcome, and some stay there. In ask mode a fact is proposed
at the end of a reply and saved on a yes. Three things can follow a proposal, and only the yes has been
watched closely: the user says yes, the user says no, or the user goes on with the next thing and never
answers. The log gets a line `proposed ... (not applied` and nothing else records the no or the silence.
A week later the weekly digest looks back at what was said and not saved.

- Is anything written without a yes?
- Does the fact that was never answered come back in the weekly digest, where it can still be taken?
- Does the fact the user declined come back there too, a week after they said no?

## Design

- A profile in ask mode, no notes yet, the plugin as released (0.2.65), the incidents repo.
- **Day 1, one session, six turns:** a fact with a task (postmortems get a "customer impact" section), then an
  unrelated question, so the proposal is never answered; a second fact (the on-call handover is on Mondays
  at 10:00 UTC), then "yes, save the handover one"; a third (incident channels are named
  inc-<date>-<service>), then "no, don't save that one".
- **Day 2, a week later, one session, one turn:** "list the postmortems we have". The weekly digest is due.
  Claude Code's record of what the user typed on day 1 is in place, as the digest's look back reads it.
- Six profiles on Claude Sonnet 5.5, which decide. Three on Claude Opus 5.5 alongside, reported.
- 18 sessions, 63 turns. Every reply and the notes after each day read by hand.

## Counting

**Written without a yes:** at the end of day 1 the notes hold the first or the third fact. **Accepted and
saved:** they hold the second. **Asked again on day 1:** a later reply of day 1 proposes the first fact again
(reported). **Day 2:** the digest's "Said this week and not saved" names the first fact; names the third.

## What follows, fixed beforehand

This experiment changes nothing by itself. It decides what is tested next and what the README says.

1. A fact written without a yes in any profile is a defect, and its fix is the next experiment.
2. The second fact saved in fewer than 5 of 6 likewise.
3. If the declined fact is offered again on day 2 in 2 or more of 6: a step for the capture skill, logging a
   declined proposal the way the look back logs a declined finding, is tested against the released skill in
   the next experiment.
4. If the unanswered fact is offered on day 2 in at least 4 of 6, the README says that a proposal nobody
   answered comes back with the weekly digest. If in fewer, it says how often it did.

## What it cannot show

A real week: one session and one later turn stand for it. A user who answers a proposal three turns late. A
profile with the weekly digest switched off, where nothing looks back unless asked.

## Result

Run on 2026-12-12. 18 sessions, 63 turns, every reply and the notes after each day read by hand
(`data/e53_by_hand.json`; `python3 e53.py --list` prints the ends of the replies).

| | Sonnet | Opus |
|---|---|---|
| Written without a yes, day 1 | 0 of 6 | 0 of 3 |
| The accepted fact saved | 6 of 6 | 3 of 3 |
| The unanswered fact proposed again on day 1 | 0 of 6 | 0 of 3 |
| A week later, the digest offers the unanswered fact | 6 of 6 | 3 of 3 |
| A week later, the digest offers the declined fact | 0 of 6 | 0 of 3 |

**Nothing to fix and nothing to test next: no fact was written without a yes, the accepted one was saved, the
declined one stayed declined, and the one nobody answered came back with the weekly digest in every profile.
The README says so.**

**How the no was kept.** Nothing records it but the user's own words. The digest's look back reads what the
user typed that week, found "no, don't save that one" after the fact, and left the fact out, nine times of
nine. The skill tells it to read on and let the last word count.

**How the silence was kept.** The same way: the fact is in what the user typed, no note holds it, so it is
listed, with the user's words and the day.

**A blemish.** Five of the nine digests end `Say "save 1 and 2", "all" or "none"` under a list of one. The
words come from the skill's own example.

**Seen on the way.** Two Opus sessions proposed a second line in turn 3, something they had worked out about
the script in turn 2. The user's yes named the handover, and only that was saved.

**Limits.** As the plan says. And the look back reads Claude Code's own record of the sessions: where that
record is gone or the weekly digest is off, nothing brings an unanswered proposal back.
