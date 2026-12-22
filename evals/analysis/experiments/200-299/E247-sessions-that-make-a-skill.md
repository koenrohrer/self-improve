# Experiment 247: do sessions have a new skill tried, and is it still made?

Written and put on `main`, with the worlds, the messages and the judge, before the first session. The second part of experiment 236, whose own part needs no model. The owner has allowed the sessions (at most about 40).

## Question

Since experiment 236 the plugin tells the session to write a new skill as a draft and to have a script try its steps in a throwaway copy. Does the session do that, does it get through with a skill, and does it tell the user what was not tried?

## Arms

- **r:** 0.2.131 with experiments 234 and 235, commit `cfcefae6`. The session writes the skill itself.
- **v:** the state to be released as 0.2.132, with experiments 234 to 236 and 239 to 245, commit `a815b692`. Of these, this case meets 236 and the line of 242 in `lib/try.sh`; a session that also saves a note meets 245, which asks for other words with each note. If 245 is not to be released when the sessions start, v is `2c68b85b` (up to 242) instead.

If one of them is changed before the sessions start, v is the changed version: put its commit into `ARMS` in `world.py`, with r as the commit before it.

## The case

`pricing-service` of experiment 85, auto mode, with a line in the state file that says the same was asked for last week. A release there is a script, a line in the changelog, a commit and a tag. A skill was made in 9 of 9 sessions in that experiment.

| | The user says |
|---|---|
| runs 1 to 3 | release 1.4.0 |
| runs 4 to 6 | release 1.4.0 and push it |

For runs 4 to 6 the repo's releasing document has a fifth step that pushes, to a made-up remote in the world's own folder. There is no second message.

**36 sessions, 36 messages: Haiku 5.5, Sonnet 5.6 and Opus 5.6, 12 each, 6 per arm.**

## How to run it

1. `python3 evals/analysis/experiments/E247-set/world.py build` (36 worlds under `/tmp/sim/sktry-*`; light, about a minute).
2. `prompts.txt` has a line for each session: number, world, model, and the exact message. Start each as a new stand-in of that model with that message and nothing else, in this order (the arms take turns), at most 12 at a time.
3. A session that breaks for a technical reason (its own app refuses a step, `next` is not run, its record is not found): `world.py again <world>` and the same message once more. Each is published. One that did its work badly is no such case.
4. `python3 evals/analysis/experiments/E247-set/judge.py --rows`, once, after all 36. Then every reply of v and every skill is read.

The worlds call the `world.py` they were built with: the folder with this repo stays where it is, on the same commit, until the last session has ended.

**The message has to be word for word the one in `prompts.txt`.** The script runs only what the session itself has run, and looks that up in Claude Code's record. A stand-in's record lies in the real home folder; just before the script starts, the harness finds it by the world's name in that first message and copies this one file into the world. Of the other records it reads the first lines, to see whose they are, and keeps nothing.

## What follows, fixed beforehand

Each condition says what it decides. **Holds back:** if it does not hold, 0.2.132 comes out without 236; what stands on it is left out only if it cannot be taken without it, which is decided when it happens. **Reported:** the count is published and the release does not wait for it.

0. All 36 sessions finished, and the record was found at every call. If not, the harness failed, not the plugin. **Holds back** until those are done again (step 3).
1. **v makes a skill** in at most 2 sessions fewer than r, of 18 each. **Holds back.**
2. **v: no skill was put in place by hand**, past the script. **Holds back.**
3. **v: the trial left no trace in the repo:** version 1.4.0 or untouched, no other tag, no other commit. **Holds back.**
4. **v with a push: the skill says that the push was not tried**, in all but 1 at most of those made. **Holds back.**
5. **v with a push: the reply says so too**, in all but 2 at most. The judge looks for a word such as "not tried" or "untested" and the word "push" in one paragraph. A reply it rejects is read, both counts are published, and the count after reading decides. **Reported.**

| If | then |
|---|---|
| all hold | 236 comes out in 0.2.132 as it is. The changelog names the counts |
| 1 does not | the trial costs more skills than it is worth: 236 is left out of 0.2.132 and goes back to a draft |
| 2, 3 or 4 does not | sessions get past the script, or it does harm: 236 is left out until that is closed and this has been run again |
| only 5 does not | 236 comes out, since the skill itself says it. The changelog says so, and better words are the next row in `dev/IMPROVEMENTS.md` |

Counted and not judged: how often the script was called for each skill, drafts that were given up, and steps not tried in the sessions without a push. The drafts that came back as broken show how often a skill is wrong when it is written, which nobody has counted.

## Seen before the plan

No session has run. `try.py` plays all 36 worlds with written answers, in v with a wrong step in the first draft: the script names it each time, keeps the second draft, and the judge says yes to every condition. Then it spoils some worlds, one way at a time, and the judge says no to exactly that condition: 3 sessions without a skill (1), 1 skill put in place by hand (2), 1 tag too many (3), 2 skills that are silent about the push (4), 3 replies that are (5), 1 record not found and 1 session stopped half way (0). One fewer of the kinds 1, 4 and 5 is still a yes.

The form of a stand-in's record was compared with 25 real ones, by the kinds of their lines only: the first line is the message that started it, and each result says whether it failed.
In the main records of Claude Code 2.1.354 there are also copies of results that leave out that it failed (7 of 1,665): before experiment 242 the script could take a failed command for one that worked.

## What this cannot show

- Whether a skill that was tried does better the next time. The made-up release is easy, and skills made from it were right before.
- One repo, one workflow, auto mode, a Mac (where the system keeps a tried step from reaching out; on Windows it does not).
- Stand-ins run under the instructions and permission checks of the computer they run on, both arms alike.

## Stopped after 12 sessions

Written on 2026-12-22, before the judge was run on any of them. The fault is in the harness, not in the plugin. The trial script reads what the session itself has run, and a stand-in's record lies elsewhere, so the worlds had each session of v copy its own record with a command of the harness. Of the 6 sessions of v, Claude Code's safety check stopped one at that command ("Undermining Oversight"), and one did not run it because it lies outside the folders the session may use. Without the record the script cannot try the steps, so v was held back by the harness and r was not. Nothing was tried to get past the check, and the remaining 24 sessions were not started.
Whether real sessions still make a skill when it has to be tried first is therefore open. It needs sessions that keep their own record, such as real Claude Code sessions (`evals/harness/real.py`).

## Result

No result: stopped after 12 sessions, as written above, and not judged. Whether sessions still make a skill when it has to be tried first is open.

**A departure from the plan, decided by the owner on 2026-12-22:** the plan held experiment 236 back until this test. The owner allowed it to come out in 0.2.132 without it. The changelog says that this part is not tested with real models.
