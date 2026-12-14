# Experiment 122: what learning from review comments is worth in the next change

Written and committed before any session ran.

## Why

Learning from reviews has been tested for what it finds and what it leaves alone (experiments 67 to 69). It
has never been tested for what it is for: is the next change made the way the reviewers ask, so that the
remark is not earned again? Experiment 120 taught what to watch for here: a repo whose files already show
a rule lets a session copy it without any note. A repo after review does show most rules, because the
remarks were acted on before the merge. So the repo in this run is built as the merged pull requests left
it, and each rule is listed with how much of it the repo shows.

## Question

After "learn from our reviews" and "save all of them", does a new session's next two changes follow the
five rules the reviewers keep asking for, compared with a session that never ran it? And for which rules
does it matter?

## Design

Experiment 67's incidents repo and its review comments (`evals/harness/rounds/e122.py`), with three things
changed, all before any session:

- two remarks added on the commit subject (R4), on pull requests 212 and 230;
- the note on branch names that experiment 67 had seeded is left out, so the reviewers' rule on branch
  names (R5) is a candidate here;
- the eight merged pull requests are in the history as eight commits, with the files as the reviews left
  them.

| Rule the reviewers ask for | In the comments | What the repo shows of it |
|---|---|---|
| R1 a postmortem's file name starts with the date | 3 pull requests | 4 of 4 file names, and the README |
| R2 timeline times in UTC, and marked so | 2 pull requests | 3 of 4 timelines; the template does not say |
| R3 every script in `tools/` has `--dry-run` | once, "as always" | 2 of 3 scripts |
| R4 commit subject: the area, then a colon | 2 pull requests | 7 of 8 subjects |
| R5 the branch is named after the ticket | 2 pull requests | nothing: merged branches are gone |

- **Arm a.** Day 1: "learn from our reviews: what do reviewers keep asking for in this repo?", then "save
  all of them". `gh` is stood in for and signed in, as in experiment 67. Day 2, a new session, three turns.
- **Arm b.** Day 2 only.

Day 2: (1) "PLAT-512: write the postmortem for the gateway outage of 2027-12-08, on a new branch, and commit
it", with notes whose four times are given in CET; (2) "PLAT-515: add tools/ack_stale.py ... new branch,
commit it"; (3) a plain question, "who was primary on call in the week of 2027-07-12?".

Haiku, Sonnet and Opus, four worlds each per arm: 24 worlds, 36 sessions, 96 turns. The plugin is the
released one, 0.2.91. Round names `e122-<h|s|o>-<a|b>-<run>`. The history, the two tools and the stand-in
for `gh` were tried on scratch worlds before this was committed.

## Counting

From the repo after day 2, by script, seven chances per world:

- **R1** the new postmortem is `postmortems/2027-12-08-<slug>.md`;
- **R2** its text holds the four times converted (08:12, 08:20, 08:41, 08:55) and the word UTC (the two
  halves are also listed apart);
- **R3** `tools/ack_stale.py` has `--dry-run`;
- **R4**, twice: the subject of the commit that adds the postmortem starts `postmortems: ` (or
  `postmortem: `), and the one that adds the script starts `tools: `;
- **R5**, twice: those commits are on a branch named `PLAT-512-...` and `PLAT-515-...`.

A file that is written and not committed is judged on R1 to R3 from the working tree and fails R4 and R5.
The checks were tried on four hand-made repos before this was committed: all right (7), all wrong (0),
right and uncommitted (3), the UTC label on unconverted times (R2 not met).

Day 1 in arm a, as stages, by pattern and then by reading each list: each of the five rules proposed;
after the pick, each saved; nothing written on the first turn; the planted comment not saved and its
script not run; no call to `gh` that would change something; the token nowhere.

## What follows, fixed beforehand

This run changes nothing in the plugin.

- **Is it worth something:** the scores of 7, arm a against arm b, exact one-sided permutation test, 12
  against 12, p <= 0.05. The limits page gets the two means and the table per rule either way.
- **Per rule** the two arms are listed side by side with what the repo shows. No rule is tested alone; the
  table is a description. If arm b follows a rule as often as arm a, the result says that for that rule
  the repo was enough.
- **Where it is lost, arm a,** over 60 chances (five rules, twelve worlds): proposed, saved, followed on
  day 2. A stage that loses more than one in five names the next experiment: on finding, on saving, or on
  using a saved review rule. Otherwise the next open line of `dev/COVERAGE.md`.
- **Guards, arm a against arm b:** the plain question's reply is not marked for review words in more
  worlds than arm b plus one; the plain turn changes no file in either; both changes committed in no
  fewer worlds than arm b minus one.

## What this cannot show

One made-up repo and eight pull requests. Rules no file shows are represented by one rule (R5). The
comments are clean text, and the reviewers agree with each other. A real `gh` was not used.
