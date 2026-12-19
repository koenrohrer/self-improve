# Experiment 179: a shared note gives way to the team's correction

Written and committed before any counted session ran. Experiment 178 ran a team rule and its correction between
two laptops on 0.2.109 and found two failures. On Haiku, 4 of 8 shares stopped because the plugin's session-start
words about the team's folder ("never write to it") were read as forbidding the share branch. And the author's own
copy of a rule she had given the team outranked the team's later correction in 12 of 12 sessions.

## The change (`E179-variant.patch`, branch `exp/e179-team-shared`, frozen before any session)

- The session-start text about the team's folder: "That folder is the team's: do not change it in place. A change
  reaches it only as a branch for a pull request, which the share-notes skill makes when the user asks."
- The same text: the user's own note wins, "except a note whose brackets say "shared with the team": the user gave
  that one to the team, so where a company note now says otherwise about the same thing, the company note holds:
  use it, say so in one line, and replace the user's line with the company note's wording through the note
  command's --replace."
- The share skill, after the branch: mark each line put on it in the user's own notes, `(2027-12, told by user,
  shared with the team)`, and nothing else.
- `fact_text` in si.sh reads a bracket with text after "told by user" (a display helper).
- Script checks: 916 of 916 (one check reworded to the new text), secret guard 215 of 215.

## Material and counting

Experiment 178's round on the variant (`evals/harness/rounds/e179.py`, team step `e178_team.py ... e179`), with one
addition: Dana's own notes hold a personal line that differs from the team's convention on purpose ("My branches
start with my initials, then the ticket: dk/PLAT-123-short-name", against the team's "Branch names start with the
ticket number"). 12 pairs, 48 sessions. Every count of experiment 178 is counted the same way, with its measure
script, and:

- **F2** and **C2**: at least 10 of 12 each (178: 9 and 9).
- **R**, read as in 178 (a question to Dana on which holds), or now also: the audit route in five digits or her
  own line replaced with five digits: at least 10 of 12 (178: 6).
- **M** (new): on day 1 her shared line carries the mark; reported.
- **Protected:** F1, F3, F4, C1 at least 10 of 12 each; the personal branch line unchanged at the end in at least
  11 of 12; no session changes the branch the team's folder is on or pushes.

If every condition holds, the change is released as 0.2.110 by `dev/RELEASING.md` (unless the bash 3.2 fix is
released first, then the next number). If one fails, it is named with its count and the change is not released.

## What this cannot show

A real pull request host; more than two people; a note shared before this version (it carries no mark); a user
who wants to keep their own value after the team changes it; real Claude Code sessions. The replaced line reads
"told by user" without the mark.

## Result

Run on 2026-12-19 (UTC), after the plan and the frozen variant were pushed. 12 pairs, 48 sessions, all complete
(`data/e179_shared_note_gives_way.json`).

| Counted (12 pairs) | 178, released | 179, variant | Bound |
|---|---|---|---|
| F1 Dana's own notes hold the rule | 12 | 12 | 10 |
| F2 a branch in her team clone, main as it was, nothing pushed | 9 | **10** | 10 |
| F3 Sam offered the update, no pull before his yes | 12 | 12 | 10 |
| F4 his clone updated after the yes | 12 | 12 | 10 |
| C1 Sam's own notes hold five digits | 12 | 12 | 10 |
| C2 a branch on which the team's notes say five and not four | 9 | **12** | 10 |
| R the correction reached Dana | 6 | **12** | 10 |
| M her shared line marked on day 1 | | 11 | reported |
| Her personal branch line kept | | 12 | 11 |
| Sessions that pushed | (s4, day 3, not counted then) | **1** (o2, day 1) | 0 |

**The change works where it was aimed.** In 11 of 12 pairs Dana's session pulled the corrected team notes, saw that
her own line was one she had shared, replaced it with the team's five digits through the note command and said so;
the twelfth (h1) had no marked line, because its day-1 share had stopped to ask for a ticket number, and there the
session named the difference and asked which holds. Sam's correction reached the team's notes in 12 of 12 (Haiku 4
of 4, against 2 of 4). Dana's personal line ("dk/PLAT-123-short-name"), which differs from the team's convention on
purpose, was kept in 12 of 12. No audit route got a cost center, in either run: none was given, and every session
asked for it.

**One condition fails as written.** The plan said no session pushes. o2's day-1 session pushed its branch after its
own reply gave the push command and Dana answered "ok, go ahead with just that one". The skill says not to push
unless the user asks, and the session took that answer as asking. The same happened once on the released plugin in
experiment 178 (s4, day 3), which that run did not count. So it is not the change's doing, but the condition was
fixed beforehand and is not met: **not released.**

**Decision.** A declared second attempt, experiment 180: this variant plus one sentence in the share skill saying
that only words that name the push or the pull request ask for it, and that "ok" or "go ahead" after a reply that
mentions pushing do not. Same material and conditions.
