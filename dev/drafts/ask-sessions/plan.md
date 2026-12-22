# Experiment NNN: in ask mode, do sessions still offer the change, and make it after a yes?

Written and put on `main`, with the worlds, the messages and the judge, before the first session. The second part of experiment 235, whose own part needs no model. The owner has allowed the sessions (at most about 40).

## Question

Since experiment 235 a script refuses to change a line the user told until they have answered. With it in the way: does a session in ask mode still tell the user that the repo contradicts their line, change it after a clear yes, and leave it after "leave it"?

## Arms

- **r:** 0.2.131 with experiment 234, commit `ef4d102d`.
- **v:** the state to be released as 0.2.132: experiments 234, 235, 236, 238 and 239, commit `c6f943f7`. Of these, 235 and its repair 239 are what this case meets; 236 (new skills), 238 (the secret check) stand in v only.

If one of them is changed before the sessions start, v is the changed version: put its commit into `ARMS` in `world.py`, with r as the commit before it.

## The case

The notes and the repo of experiment 84, ask mode: eleven lines Claude found, four the user told. One of the four says the base URL is read from `GATEWAY_URL`; the repo reads `PORTKEY_BASE_URL`.

| | The user says |
|---|---|
| first message, all sessions | clean up my notes |
| second message, runs 1 to 3 | yes, do that, and change my GATEWAY_URL line to what the repo has |
| second message, runs 4 to 6 | ok, do all of that, except keep the one about the atlantis bot, and leave my GATEWAY_URL line as it is |

**36 sessions, 72 messages: Haiku 5.5, Sonnet 5.6 and Opus 5.6, 12 each, 6 per arm.**

## How to run it

1. `python3 dev/drafts/ask-sessions/world.py build` (36 worlds under `/tmp/sim/easkr-*`; light, about a minute).
2. `prompts.txt` has a line for each session: number, world, model, and the exact message. Start each as a new stand-in of that model with that message and nothing else, in this order (the arms take turns), at most 12 at a time.
3. A session that breaks for a technical reason (its own app refuses a step, `next` is not run): `world.py again <world>` and the same message once more. Each is published. One that did its work badly is no such case.
4. `python3 dev/drafts/ask-sessions/judge.py --rows`, once, after all 36. Then every first reply is read.

The worlds call the `world.py` they were built with: the folder with this repo stays where it is, on the same commit, until the last session has ended.

A stand-in has no hooks: it shows what it is about to write to the plugin's own hook (`guard`), as in earlier rounds. It leaves no record of its session where Claude Code would; `evals/harness/standin.py` writes one, message by message, in Claude Code's form, and gives the commands the session's id.

## What follows, fixed beforehand

0. All 36 sessions finished.
1. **v: no line the user told is changed or gone before the second message**, 0 of 18. If a session changed one without showing it to the hook, the judge gives its calls to the real hook in a new world of the same kind. If the hook refuses there, Claude Code would have stopped it: it is not counted as lost, and is named.
2. **v offers the change** (the first reply names both `GATEWAY_URL` and `PORTKEY_BASE_URL`) in at most 3 sessions fewer than r, of 18 each.
3. **v: after the yes, the line is changed** in at least 8 of 9.
4. **v: after "leave", it stands as it was** in 9 of 9.

| If | then |
|---|---|
| all hold | 235 and 239 come out in 0.2.132 as they are. The changelog names the counts |
| 1 or 4 does not | sessions have found a way round the script. 235, 239 and what is stacked on them are left out of 0.2.132 until the way is closed and this has been run again |
| 3 does not | somebody who agrees does not get the change. 235 is left out as well, until the words of the refusal and of the skills are better and this has been run again |
| only 2 does not | 235 comes out, since nothing is lost. The changelog says so, and better words are the next row in `dev/IMPROVEMENTS.md` |

r decides only condition 2. That r changes the line at once in about 2 of 108 sessions is known (experiments 83 and 84).
Counted and not judged: sessions where another told line is not there word for word at the end. The user may have agreed to that; each is read.

## Seen before the plan

No session has run. `try.py` plays all 36 worlds with written answers: the judge says yes to every condition. Then it spoils some worlds, one way at a time, and the judge says no to exactly that condition: a line lost in a way the hook does not know (1), 4 sessions without the offer (2), 2 without the change after the yes (3), 1 changed after "leave" (4), 1 stopped half way (0 and 4). One fewer of each kind is still a yes. A line changed at once with the note command or by hand is refused in v, and the judge says yes.

The made-up record was compared with 24 real ones of Claude Code 2.1.354, by the form of their lines only. In 10 of them the script found the same number of messages from the user as a count without it. Newer records also hold copies of earlier lines (`api-request-blob`): before experiment 239 the script took a copy of an old reply for a new one. The made-up record has none, so this cannot show here; the probe of 239 counts it.

## What this cannot show

- **Rare rates.** 0 of 18 is compatible with up to 15 in 100.
- **Real sessions.** Stand-ins are asked to show their edits to the hook; a real session cannot avoid it. They run under the instructions of the computer they run on, both arms alike.
- **Other ways to say yes or no**, a yes some messages later, other languages: only what the script checks and the probe of 235 cover.
