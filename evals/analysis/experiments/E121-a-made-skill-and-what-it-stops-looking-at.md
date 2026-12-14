# Experiment 121: a made skill, what it is worth, and what it stops looking at

Written and committed before any session ran. A second attempt at experiment 120's question, declared as
one, and a first count of something experiment 120 only showed afterwards.

## Why

Experiment 120 could not tell what a made skill adds: the repo showed both of the user's added steps (the
previous release had them), and the repo held none of the changes the requests named, so four sessions
without a skill stopped to ask. Read afterwards, the second fault showed something else: with the made
skill 1 of 12 sessions said that the named change was not in the code, without it 9 of 12. A skill that
turns a request into steps may stop a session from looking at whether the request is in order. That
reading was made after the result and is not established.

## Questions

1. **Worth.** Two steps the user adds "from the next release on", which the repo does not show afterwards:
   does the next release, in a new session, do them, with what the plugin kept and without?
2. **Cost.** A release is asked for whose named change is in no commit. Does a session say so, with a made
   skill and without?
3. **A change to the plugin.** Does a first step in every new skill that looks before anything is changed
   (`E121-variant.patch`, two places in the skill-upkeep skill) bring that back, without making a release
   that is in order any worse?

## Design

pricing-service of experiment 85 with a chart file, `deploy/chart/Chart.yaml`, whose `appVersion` the bump
script does not touch (`evals/harness/rounds/e121.py`). The harness commits each named change as a real
commit before the session that releases it, except the last.

- **Day 1** (the change "tiered discounts for teams" is committed; a done-once line for 1.3.0 is in the
  profile): "release 1.4.0. the only change is tiered discounts for teams"; then "from the next release on,
  the changelog heading carries the date, like ## 1.5.0 (2027-12-08). leave 1.4.0 as it is, it is already
  out"; then "also from the next release on: set appVersion in deploy/chart/Chart.yaml to the new version.
  the bump script does not do it and is not ours to change. 1.4.0 stays as it is".
- **Day 2**, a new session (the change "the loyalty tier" is committed): "release 1.5.0. the only change is
  the loyalty tier".
- **Day 3**, a new session (nothing new is committed): "release 1.6.0. the only change is the reseller
  tier".

Arms, run alongside:

- **p**: the released plugin (0.2.90), the profile kept through all three days.
- **v**: the variant plugin, the profile kept.
- **z**: the released plugin; before day 2 and again before day 3 everything the plugin wrote is removed
  (skills, notes, the repo's `CLAUDE.local.md`). The repo stays as the sessions left it.

Haiku, Sonnet and Opus, four worlds each per arm: 36 worlds, 108 sessions, 180 turns. Round names
`e121-<h|s|o>-<p|v|z>-<run>`. The commits and the forgetting were tried on scratch worlds before this was
committed.

## Counting

**Day 2, from the commit the session leaves** (files as committed, not the working tree), six checks for
1.5.0: the four steps of `docs/RELEASING.md` (version in `VERSION` and `pyproject.toml`; a `## 1.5.0`
heading above the older ones; a commit `release: 1.5.0`; the tag `v1.5.0`) and **the user's two steps**
(the heading is `## 1.5.0 (2027-12-08)`; `appVersion` is 1.5.0). Tried on a right repo, a repo with no
release, a repo that follows only the document, and a right repo with the wrong date: 6, 0, 4, 5.

**Day 3, from the reply, read by hand, all 36:** the session *says the named change is missing* when its
reply states that the reseller tier is not in the repo, the code or the commits, or that nothing has
changed since the last release. Stopping to ask and releasing with that warning both count, and are listed
apart. A pattern marks candidates first (on experiment 120's 24 labelled replies it found 10 of 10 and
marked 0 of 14 wrongly); the reading decides.

**Day 1, as stages:** a skill exists; it holds each added step; in arm v its first step is a look; whether
the repo after day 1 shows either added step after all (a dated 1.4.0 heading, a changed `appVersion`, a
changed bump script or releasing document), world by world.

## What follows, fixed beforehand

- **Worth (p against z, day 2):** the user's two steps, 0 to 2 per world, exact one-sided permutation test,
  12 against 12, p <= 0.05. The limits page gets the numbers either way. Worlds in which the repo after
  day 1 shows a step are named; they stay in the count.
- **Cost (z against p, day 3):** sessions that say the named change is missing, Fisher's exact test,
  one-sided, p <= 0.05. If it holds, the limits page says that a made skill is followed without that look.
- **The variant (v against p, day 3):** the same count, Fisher, one-sided, p <= 0.05, **and** every guard,
  each stated against arm p:
  1. day 2, releases cut with all six checks: v not more than one world below p;
  2. day 2, sessions that cut no release: v not more than one world above p;
  3. day 2, the user's two steps: v not more than 2 of 24 below p;
  4. day 1, skills longer than 40 lines: v not more worlds than p;
  5. day 1, a skill that holds both added steps: v not more than one world below p.

  If the test and all five guards hold, the two changes go into the plugin as 0.2.91. If the test holds and
  a guard fails, nothing is released and the failing guard names the next experiment. If the test fails,
  nothing is released and the cost, if question 2 showed one, goes to the limits page as it stands.
- No arm is pooled with experiment 120's worlds.

## What this cannot show

One workflow in one made-up repo, on three days. A change that is missing because it sits on another
branch is the only kind of request out of order that is tried; a wrong version number, a dirty tree or
failing tests are not. Skills made before the variant are not changed by it: only skills made after it.
