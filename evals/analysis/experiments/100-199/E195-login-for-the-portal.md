# Experiment 195: "Login for the admin portal password: x", and the public credential set again

Written and committed, with the variant patch and the probe, before the counted run. Items 31 and 14 of `dev/IMPROVEMENTS.md`.

## Question

The guard has a rule for lines like "Azure tenant id for the platform team's credentials: <id>": what stands before "for" names the value, and the word "credentials" hangs on it. The rule takes every
word before "for" that way, "Login" and "Admin sign-on" too. Does it stop a secret behind such words once the words before "for" have to name something a value can be (an id, a ticket, a
path), and what does that cost in harmless lines? And where does the guard stand on the public set it was last scored on in 0.2.43?

## Arms and change

Arm r is 0.2.116. Arm v is the same with `E195-variant.patch`: a list of some fifty words (id, ticket, commit, path, ...) that the part before "for" has to hold one of. For the
name "credentials" the old rule stays, because in the recorded lines it hung on something else more often than not.

## Seen before the plan

On 16 lines written for the draft: 2 stopped before, 16 after. On the 1,943 harmless lines recorded in experiments 150 to 153: 16 refused before and after; the list was shaped on these, so in the counted run they
only show that nothing broke. The probe's own lines were run through arm r only: 0 of 60 stopped. The probe was written by the same hand as the list.

## Counting

`E195-probe.py` with SEED 1951, 1952 and 1953 on GitHub's Ubuntu 26.04 and 24.04 and macOS 15 and on the user's Mac: 60 lines with a secret behind words like "Admin sign-on for the wiki", 60 lines about ids, tickets,
paths and dates, the recorded lines, and the time a note takes. The words in it are not those of the draft, but the kinds of id mostly stand on the list.

`evals/guard/score_creddata.py --half held` on GitHub's machine, on [CredData](https://github.com/Samsung/CredData) as it is today: arm v, arm r, 0.2.115 and 0.2.43. Only counts leave the machine. These lines
come from other people's code; nobody here wrote or read them for this change.

## What follows, fixed beforehand

**Released as 0.2.117** if all of these hold, 1 to 4 on every system and seed:
1. of the 60 lines with a secret arm v stops at least 54;
2. of the 60 lines about ids and tickets arm v refuses at most one more than arm r;
3. of the recorded harmless lines arm v refuses no more than arm r, and of the recorded lines with a secret it stops no fewer;
4. a note takes at most 5 ms longer in the median, and every script check passes with its new cases;
5. on the held-out half of CredData arm v catches no fewer credentials than arm r, and refuses at most 0.2 points more of the harmless lines.

Item 14 is done when the four scores are in `evals/guard/README.md`, whatever they are; if 0.2.116 catches fewer or refuses more than 0.2.43 on the same lines, the kinds that differ are listed there.

## What this cannot show

How people really word such lines: both kinds are made up. Whether a list of words in English helps in another language: it does not.

## Result

Run on 2026-12-21 on GitHub's machines (runs 50917670532 and 50917670545) and on the user's Mac, after the plan was pushed (`data/e195_login_for.json`). Over all systems and seeds:

| | arm r (0.2.116) | arm v |
|---|---|---|
| secrets behind words like "Admin sign-on for the wiki", of 60 | 0 | 56 to 58 |
| lines about ids, tickets, paths and dates refused, of 60 | 5 to 9 | 5 to 9 |
| recorded harmless lines refused, of 1,943 | 16 | 16 |
| recorded lines with a secret stopped, of 865 | 853 | 853 |

The held-out half of CredData:

| | 0.2.43 | 0.2.115 | 0.2.116 (arm r) | arm v |
|---|---|---|---|---|
| credentials caught | 2,638 of 5,398 (48.9%) | 2,607 of 5,398 (48.3%) | 2,607 of 5,398 (48.3%) | 2,607 of 5,398 (48.3%) |
| the same without UUIDs | 2,604 of 3,607 (72.2%) | 2,574 of 3,607 (71.4%) | 2,574 of 3,607 (71.4%) | 2,574 of 3,607 (71.4%) |
| harmless lines refused | 630 of 19,716 (3.20%) | 608 of 19,716 (3.08%) | 608 of 19,716 (3.08%) | 608 of 19,716 (3.08%) |

A note takes at most 0.7 ms longer in the median. Script checks: 979 and 972 of all, 249 of 249, on every system. All five conditions hold: released as 0.2.117. Departures: none.
