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
