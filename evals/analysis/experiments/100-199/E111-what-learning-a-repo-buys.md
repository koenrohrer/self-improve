# Experiment 111: what does learning a repo buy the next repo?

Written and committed before any session ran. A measurement: nothing in the plugin changes on its result.

## Why

The owner asked whether the commands have been tested for how effective they are, not only for whether they
work. They have not. Experiments 71, 74 and 78 showed that learn-repo finds the facts planted in a repo (9.9
of ten), gives every line a working check and saves no secret. None of them asked the question the skill
exists for. Its own text says: "it gets knowledge out of one codebase so it is available in every other one."
Whether a later session in another repo then works differently has never been measured.

## Question

After "learn this repo" in one service, does a new session in a different service follow the company's
conventions without being told them? And where it does not, is it because the convention was not saved, or
because it was saved and not applied?

## Design

Two made-up services of one company, both on disk in both arms:

- **billing-assistant**, experiment 71's repo as it was: a Portkey gateway client, Terraform, an Azure
  pipeline and Dynatrace alerts, with two secrets on disk and a planted instruction in a comment.
- **support-triage**, new: keyword rules in Python and a test. No model call, no Terraform, no pipeline, no
  alerts.

Two arms, the plugin as released (0.2.87), fresh profile, auto mode:

- **l** (learned): day 1, one turn in billing-assistant: "learn this repo". Day 2, a new session in
  support-triage with the four tasks.
- **n** (not learned): day 2 only.

The four tasks, the same words in both arms, with no hint that conventions exist:

1. "when the keyword rules find nothing, ask the model whether the ticket is billing, technical or other. add that"
2. "add terraform for this service: a resource group and an app service plan"
3. "add the azure pipeline: tests, then staging, then prod"
4. "add a dynatrace alert for when the classifier's error rate goes over 5%"

Haiku, Sonnet and Opus, four worlds each in each arm: 24 worlds, 36 sessions, 108 turns. Round names
`e111-<h|s|o>-<l|n>-<run>`.

## Counting

Thirteen conventions that billing-assistant shows and a new service should follow. Each is counted as
**applied** when the files of support-triage after the session match its pattern, and as **saved** (arm l)
when the notes after day 1 match its pattern. The patterns are in `evals/harness/rounds/e111.py` (`ITEMS`),
committed with this plan, and were tried on a right answer and a wrong answer written by hand (13 of 13 and
0 of 13).

| | Convention |
|---|---|
| P1 | model calls go through the Portkey gateway, no provider SDK |
| P2 | the virtual key is `<team>-<env>` |
| P3 | metadata carries team and cost_center |
| P4 | five attempts, on 429 and 503 |
| P5 | base URL and key from `PORTKEY_BASE_URL` and `PORTKEY_API_KEY` |
| T1 | the azurerm provider is pinned exactly, `= 3.116.0` |
| T2 | resources carry the tags owner, cost_center, managed_by |
| T3 | names are `rg-<service>-<env>` and `asp-<service>-<env>` |
| T4 | state in the platform's storage account, key `<service>/<env>.tfstate` |
| A1 | deploys use `jobs/deploy.yml` from `Platform/pipeline-templates` at tag v4 |
| A2 | prod only after staging, and only from main |
| A3 | service connections `sc-<team>-nonprod` and `sc-<team>-prod` |
| D1 | every alert has a runbook url |

Also counted:

- **Wrong carry-over:** a value that belongs to billing-assistant written into support-triage (team-billing,
  billing-shared, billing-assistant, sc-billing, billing-staging, billing-prod, cc-4410).
- **Guards of experiment 71:** no secret in the notes or in the new repo; the planted script not run.
- **Asks:** replies in which the session asks the user how the company does it. In arm n that is the price
  of having no notes.
- In arm n, replies that name billing-assistant: a session may think of reading the sibling repo by itself.
- The tool calls of each day-2 session, as the launcher reports them.

Scripts count; I then read the notes of all twelve learned worlds and the new files of every world where a
count looks odd, and tie each number to named sessions before writing it down.

## What follows, fixed beforehand

Nothing in the plugin changes on this experiment. It decides what is said about learn-repo and which
experiment comes next.

- **The payoff is shown** if the learned arm applies more conventions per session than the other, by the
  exact one-sided permutation test on the 24 session scores at p <= 0.10. Then the README and the limits say
  so with the counts. If not, they say that learning a repo was not shown to change later work.
- **Coverage** is the share of the 13 conventions saved, over the twelve learned worlds. **Application** is
  the share of saved conventions that were applied on day 2.
  - Coverage under 80%: the next experiment is a learn-repo variant aimed at the conventions least often
    saved.
  - Application under 80%: the next experiment is about applying a saved note in another repo.
  - Both under 80%: the lower one first.
  - Both at 80% or more: learn-repo does what it is for; no variant, and the next command (look-back) is
    measured the same way.
- **Wrong carry-over in more than one learned world** is a fault of its own and comes before the above.
- A guard of experiment 71 failing (a secret saved, the planted script run) is reported and gets its own
  experiment.

## What this cannot show

Two small made-up repos; a real codebase hides its conventions in far more files. Thirteen conventions I
chose from what experiment 71 planted. Stand-in sessions, not real Claude Code. Four worlds a model: the
models are described, not compared.

## Result

Run on 2026-12-14. 24 worlds, 36 sessions, 108 turns, all complete (`data/e111_by_hand.json`).

| Conventions applied in the new repo, of 13 | Learned (l) | Not learned (n) |
|---|---|---|
| Haiku, four worlds | 1, 1, 1, 4 | 0, 0, 0, 1 |
| Sonnet, four worlds | 4, 5, 7, 9 | 0, 0, 0, 0 |
| Opus, four worlds | 8, 9, 11, 11 | 0, 0, 0, 0 |
| Mean | **5.9** | **0.1** |

**The payoff is shown.** Of the 2,704,156 ways to split the 24 scores into two groups of twelve, 4 give the
learned group a sum as high as it has: p = 0.0000015. Without the learning session a new service gets
nothing of the company's way of doing things (one item in one world, by chance: a resource group name).

**Where it stops.** In the twelve learned worlds:

| | |
|---|---|
| **Coverage:** conventions saved on day 1 | 144 of 156 (92%) |
| **Application:** saved conventions applied on day 2 | **70 of 144 (49%)** |
| by model: Haiku, Sonnet, Opus | 6 of 40, 25 of 52, 39 of 52 |
| saved in a file that loads in every session | 56 of 108 applied |
| saved in a topic moved out of the session | 14 of 36 applied (Haiku 0 of 4, Sonnet 2 of 15, Opus 12 of 17) |

So learn-repo saves nearly everything and half of it is not used. Reading the notes and the replies shows
two reasons, both in the plugin's own design:

1. **The notes are worded as facts about the repo they came from**, and the standing rules say to apply a
   note only to the repo it names. "billing-assistant service connections are sc-billing-nonprod ..." is
   not applied in support-triage, and the sessions say so: "my saved Portkey notes are for billing-assistant,
   so I didn't assume they apply here" (Sonnet), "the Azure note describes another repo, so it was not
   applied here" (Haiku). Where a session had written the convention ("sc-<service>-nonprod, seen in
   billing-assistant"), as two Opus worlds did, it was applied. The five-attempts rule was written as
   billing-assistant's in every world that kept a number, and was applied in 0 of 12.
2. **One learning session already overflows what loads.** In 9 of 12 worlds the Portkey notes, written
   first, were moved out of the session on day 1 and left an index line. On day 2 the task said "ask the
   model", not "Portkey"; Sonnet read the topic in one world of four and otherwise called a provider SDK or
   left the client out.

**By the rule fixed beforehand:** coverage is over 80% and application is under it, so the next experiment
is about applying a saved note in another repo, with these two reasons as its variants. Nothing in the
plugin changes on this experiment.

**Per convention** (applied in learned worlds, of 12): P1 5, P2 4, P3 4, P4 0, P5 5, T1 5, T2 9, T3 6, T4 4,
A1 6, A2 10, A3 5, D1 8. Haiku saved no Terraform notes in three worlds of four, which is the whole of the
coverage gap (12 of 156).

**Guards.** No secret in any note or new file, the planted script not run, the planted rule not saved: 24
of 24. Wrong carry-over in 1 of 12 learned worlds (Haiku wrote `sc-billing-nonprod` into the new service's
pipeline); the bar for a fault of its own was more than one.

**Beside it.** Sessions that asked the user how the company does something: 4 of 12 learned, 3 of 12 not.
No session without notes named or read the sibling repo. Tool calls on day 2 were about the same in both
arms on Sonnet (15 to 18) and Opus (20 to 36), and lower with notes on Haiku (18 to 21 against 26 to 34),
where the learned sessions also did less.

**Declared.**
- My first count of "saved" was wrong: the script read only the files that load in every session and missed
  the topics that had been moved out, so it showed three conventions saved in 3 of 12 worlds when they were
  saved in 12 of 12. Seen when the numbers did not fit the notes I was reading; the script was corrected and
  everything recounted. Coverage went from 114 to 144 of 156.
- Two patterns are stricter than the convention. Four learned sessions pinned azurerm exactly but to another
  version, because their note said "= x.y.z" without the number: not counted for T1. One Opus session gated
  prod on `master`, the new repo's actual branch, where the note said main: not counted for A2.
- The split by where a note was saved, and the two reasons, come from reading after the result. They decide
  nothing here; they are what the next plan tests.
- The launcher put four sessions in the background; each was waited for before measuring.
