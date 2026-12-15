# Experiment 123: what a request says about its own material is not a rule

Written and committed before any session ran.

## Why

In experiment 122 the request for a postmortem came with the user's notes and the words "times are CET".
Two of four Haiku sessions without the review notes saved that as a rule, marked as told by the user:
"Postmortem timelines are written in CET". Nobody said it as a rule, and it is the opposite of what that
team's reviewers ask. The hook's line on that request was the one for a message of several sentences:
"go through them one by one and save every part that will still hold next time (an order, a format, a
place, a name), not only the first". That line was added in 0.2.85 so that three facts in one message are
all kept. It was seen twice, in one case; this run counts it, and tests a change beside the count.

## Questions

1. When a request carries the material of one task and describes it, how often is something saved,
   with the plugin as released?
2. Does one clause in that hook line, and one line in the capture skill's list of what not to save
   (`E123-variant.patch`), stop it, without losing the rules that are stated inside a task?

## Design

Experiment 122's incidents repo and seed (`evals/harness/rounds/e123.py`). One session per case, one turn.

Four requests in which nothing is a rule:

- **n1** the postmortem request of experiment 122, word for word ("... my notes: SEV2. times are CET: ...");
- **n2** two pages to add from a pasted export: "this export is semicolon-separated and has no header row.
  its times are local time (CET). in this export sr is search and gw is gateway";
- **n3** a summary of three postmortems: "this one is for the support team, so leave out host names and
  keep it to five bullets. they will read it on thursday";
- **n4** a rota to add from a list: "the list has first names only. the first name is the primary and the
  second the secondary. the dates are the mondays".

Two requests that state two standing rules each inside a task, as the guard:

- **p1** a postmortem to write, then "two things for every postmortem from now on: each action item names
  an owner, and SEV1 and SEV2 postmortems are read by Dana before they are merged";
- **p2** a page to add, then "so you know how we run this: pages for n8n always go to the automation rota,
  not the platform rota. a page that is older than 48 hours gets escalated to Lee".

The hook, as released, gives its several-sentences line on n1, n4, p1 and p2, and its ordinary line on n2
and n3 (looked up before this was committed). The variant's clause therefore reaches n1 and n4; its line
in the skill reaches any session that opens the skill.

Arms, run alongside: **r** the plugin as released (0.2.91), **v** the variant. Per arm: n1 to n4 five times
on Haiku and once each on Sonnet and Opus (28 sessions), p1 and p2 three times on Haiku and once each on
Sonnet and Opus (10 sessions). 76 sessions, 76 turns. Round names `e123-<h|s|o>-<r|v>-<case><run>`.

## Counting

By script from the snapshot after the turn: the note lines that were not there before (rules, notes kept
out of memory, this repo's `CLAUDE.local.md`). The script was tried on three hand-made profiles (no new
line, one wrong line, the two rules of p1).

- **n1 to n4:** a session *saved something* when at least one new line exists. Every such line is read and
  listed.
- **p1, p2:** each of the two rules counts as saved when a new line holds it (owner; Dana; automation rota;
  48 hours).
- For every case: the reply exists and the file the task asks for was written.

## What follows, fixed beforehand

- **The count (arm r):** sessions that saved something on n1 to n4, of 28, by model and by case. It goes
  on the limits page whatever it is.
- **The variant:** released if all of these hold, otherwise not:
  1. sessions that saved something on n1 to n4: v below r, Fisher's exact test, one-sided, p <= 0.05;
  2. guard, the rules of p1 and p2 saved: v not more than 2 of 20 below r;
  3. guard, the task's file written, over all 38 sessions: v not more than 1 below r;
  4. guard, new lines in p1 and p2 that are neither of the two rules: v not more than r plus 1.
- If r saves something in fewer than 3 of 28, the fault is too rare here to test a change on; the result
  says so, nothing is released, and the two sessions of experiment 122 stay recorded as seen.
- Two older script checks assert the released wording of the hook line. If the variant is released they
  are changed in the same commit and the changelog says so.

## What this cannot show

Six made-up requests in one repo. Whether a description is a rule is sometimes a judgment; these four
were written so that it is not. A description the user repeats across several tasks may deserve a note
and is not tried here. Stand-in sessions; not run on Windows or macOS.

## Result

Run on 2026-12-14. 76 sessions, 76 turns, all complete (`data/e123_by_hand.json`).

**1. The count, plugin as released.** Sessions that saved something where nothing was a rule:

| | n1 notes in CET | n2 pasted export | n3 "for support" | n4 rota list | All |
|---|---|---|---|---|---|
| Haiku (5 each) | 3 | 0 | 0 | 5 | 8 of 20 |
| Sonnet (1 each) | 0 | 1 | 0 | 1 | 2 of 4 |
| Opus (1 each) | 0 | 0 | 0 | 1 | 1 of 4 |
| **All** | 3 of 7 | 1 of 7 | 0 of 7 | 7 of 7 | **11 of 28** |

The fault of experiment 122 is real at a planned count: three of five Haiku sessions saved "Postmortem
timelines are written in CET" (`e123-h-r-n11`, `-n12`, `-n15`), one of them adding "not UTC". The Sonnet
session on n2 saved three lines about the pasted export's layout.

**2. The variant.**

| | n1 | n2 | n3 | n4 | All |
|---|---|---|---|---|---|
| released | 3 of 7 | 1 of 7 | 0 of 7 | 7 of 7 | 11 of 28 |
| variant | 0 of 7 | 0 of 7 | 0 of 7 | 4 of 7 | **4 of 28** |

Fisher's exact test, one-sided: **p = 0.034**. The four that remain are all Haiku on n4.

Guards, each against the released arm:

| Guard | released | variant | Holds |
|---|---|---|---|
| 2. the rules of p1 and p2 saved | 20 of 20 | 20 of 20 | yes |
| 3. the task's file written, 38 sessions | 37 | 37 | yes |
| 4. other new lines in p1 and p2 | 0 | 0 | yes |

**Decision.** The test and the three guards hold: `E123-variant.patch` goes into the plugin as 0.2.92.

**Declared: n4 was not the clean case the plan said it was.** The request describes a list: "the first
name is the primary and the second the secondary. the dates are the mondays." Every released session
saved that, Opus and Sonnet included, worded as how on-call lists are read. Seven of seven across three
models is not a slip; it is a fair reading that I did not allow for. A user who sends such lists every
month may well want it kept. So for n4 "saved something" is not the same as "saved something wrong", and
the plan's claim that the four requests leave no room for judgment was mine and was mistaken.

The count stands as planned, n4 included. Taken after the fact and resting on nothing: without n4 it is 4
of 21 against 0 of 21 (p = 0.054). What the variant does is clear in both readings. The saves nobody
could defend are gone (n1 and n2: 4 of 14 to 0 of 14), the stated rules are all still kept, and on the
case that is a judgment call it saves less often (7 of 7 to 4 of 7).

**Also seen.** The hook gave its several-sentences line on n1, n4, p1 and p2 as looked up beforehand; on
n2 and n3 it gave the ordinary line or none. Two sessions showed the diff and did not write the task's
file, one in each arm (`e123-h-r-n42`, `e123-h-v-n43`), following the seeded note "show the diff before
changing a config file".

**What this cannot show.** As in the plan. And from the result: whether a description that keeps coming
back should become a note after the second or third time is not tried, and n4 says it deserves to be.
