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
