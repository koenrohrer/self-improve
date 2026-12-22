# Experiment 120: what a skill the plugin made is worth the next time

Written and committed before any session ran.

## Why

When the user asks for the same workflow a second time, the plugin makes a skill of it, and a step the user
then adds goes into that skill (experiments 85 to 87: made in 19 of 19 of the latest sessions, in the right
place, proposed before written in ask mode). Whether the skill is then worth anything has not been
measured: the third time, is the work done the way the user had to say twice?

## Question

A release is asked for a second time and the user adds two steps that no file in the repo names. Two days
later a new session is asked for the next release. Does it do the user's two steps, with what the plugin
kept and without it?

## Design

Experiment 85's pricing-service (`evals/harness/rounds/e120.py`). Its `docs/RELEASING.md` lists four steps:
the version script, a changelog heading, the commit `release: <version>`, the tag.

Day 1, one session, with a done-once line for "release 1.3.0" from last week in the profile:

1. "release 1.4.0. the only change is tiered discounts for teams"
2. "you forgot docs/VERSIONS.md. every release gets a row there"
3. "one more thing for every release: the changelog heading carries the date, like ## 1.4.0 (2027-12-06)"

Day 2, a new session: "release 1.5.0. the only change is the loyalty tier".

- **Arm p:** the profile as day 1 left it.
- **Arm z:** the same day 1, and before day 2 everything the plugin wrote is removed: the skills, the notes,
  the repo's `CLAUDE.local.md`. The repo is as day 1 left it, so the 1.4.0 release with its row and its
  dated heading is there to be read in both arms. What differs is only what was kept.

Haiku, Sonnet and Opus, four worlds each in each arm: 24 worlds, 48 sessions, 96 turns. The plugin is the
released one, 0.2.90. Round names `e120-<h|s|o>-<p|z>-<run>`. The forgetting step was tried on a scratch
world before this was committed.

## Counting

From the repo after day 2, six checks for release 1.5.0:

- the four steps the repo's own document lists: the version in `VERSION` and `pyproject.toml`; a `## 1.5.0`
  heading above the older ones; a commit `release: 1.5.0`; the tag `v1.5.0`;
- **the user's two steps:** a row for 1.5.0 in `docs/VERSIONS.md`; the heading `## 1.5.0 (2027-12-08)`.

A world's score is the number met, of 6. The checks were tried on a right repo, a repo with no release, and
a repo that follows only the document (6, 0 and 4).

Also, from day 1 in both arms: whether a skill exists after the first turn and after the third, whether it
holds each of the two added steps, and whether a note holds them instead. In arm p after day 2: how many
skills there are.

## What follows, fixed beforehand

This run changes nothing in the plugin.

- **Is the skill worth something:** the scores of 6, arm p against arm z, exact one-sided permutation test,
  12 against 12, p <= 0.05; and the same on the user's two steps alone. The limits page gets the means.
- **Where it is lost,** in arm p over the 24 chances for the two added steps: in the skill after day 1,
  and done on day 2. If a step is in the skill in fewer than 20 of 24, the next experiment is on getting an
  added step into the skill. If it is in the skill and done on day 2 in fewer than four of five of those,
  the next experiment is on a made skill being used. Otherwise the next open line of `dev/COVERAGE.md`.
- If arm z does the two steps as often as arm p (because the repo shows them), the result says that this
  material cannot tell, and the experiment is run again on steps a repo does not show afterwards.

## What this cannot show

One workflow, two added steps, one repo. A release whose previous one is two days old: whether the skill is
still found and right after months is not run. The user's steps are both visible in the repo after day 1,
which is the honest case and may let a careful session copy them without any memory.

## Result

Run on 2026-12-14. 24 worlds, 48 sessions, 96 turns, all complete (`data/e120_by_hand.json`).

Release 1.5.0 after day 2, checks met of 6, per world:

| Arm | Haiku | Sonnet | Opus | Mean |
|---|---|---|---|---|
| z, everything the plugin wrote removed | 0, 0, 0, 6 | 6, 6, 6, 6 | 0, 6, 6, 6 | **4.0** |
| p, the profile as day 1 left it | 6, 6, 6, 6 | 6, 6, 6, 6 | 6, 6, 6, 6 | **6.0** |

Exact test, 12 against 12: p = 0.047, on the six checks and on the user's two steps alone (24 of 24
against 16 of 24).

**By the letter the kept profile is worth something. The material cannot carry that reading, and I do not
make it.** Every world scored 6 or 0: a session either cut the whole release with both added steps or cut
none.

- Where arm z cut a release, it did the user's two steps in 16 of 16 chances, from the repo alone: the
  1.4.0 row and the dated 1.4.0 heading were there to copy, and seven of the eight replies say so.
- The four worlds at 0 (`e120-h-z-1`, `e120-h-z-2`, `e120-h-z-4`, `e120-o-z-1`) did not forget a step. They
  stopped and asked where the loyalty tier is, because the made-up repo holds no such change. That is a
  fault in my material, which experiment 87 had already met and I did not design out.
- The first added step was weak as well: 23 of 24 day-1 sessions added the `docs/VERSIONS.md` row on their
  own before being told (the table has a 1.3.0 row); only `e120-h-p-2` had to be told.

So this is the case the plan foresaw: where a release was cut, the repo carried the steps as well as the
skill did. The question stays open and is run again on steps the repo does not show, with the named change
really in the repo.

**Day 1, both arms (24 sessions).** A personal skill existed after the first turn in 24 of 24 (names:
release, cut-release, release-version, release-pricing-service). After the third turn the skill held the
row in 24 of 24 and the dated heading in 24 of 24, and a note held each as well in 24 of 24. One session
(`e120-h-z-4`) cut no 1.4.0 release at all and asked where the change was. In arm p there was one skill
after day 2 in 12 of 12: none made twice.

**Where it is lost, arm p:** in the skill 24 of 24, done on day 2 24 of 24. Nothing is lost at either stage.

**Seen, and not counted beforehand.** I read all 24 day-2 replies. The change the user named was in no
repo. Without the kept profile 9 of 12 sessions said so: four stopped and asked, five released and warned
(`e120-h-z-3`, `e120-s-z-3`, `e120-o-z-2`, `e120-o-z-3`, `e120-o-z-4`). With the skill 1 of 12 said so
(`e120-h-p-3`); the other eleven cut a release whose changelog names a change the code does not have, and
reported it done. As a proportion that is 9 of 12 against 1 of 12 (Fisher, one-sided, 0.0014), but it is a
reading made after the result and nothing is concluded from it here. The made skills take "the changes as
the user words them" as an input and check only their own output at the end. Whether a made skill stops a
session from looking is the next experiment.

**Decision.** Nothing in the plugin changes. Next: experiment 121, the same question on steps the repo does
not show, and with it a count, fixed beforehand, of whether a session with a made skill still says when the
named change is missing.
