# Experiment 283: "undo that" with the undo command

Written and put on `main`, with the worlds, the messages, the judge and the patch, before the first session. Beside row 15 of `dev/IMPROVEMENTS.md`.

## Is a session test still missing?

**Not for the row's own line.** It asks for a script, and that is done in 0.2.121 (experiment 202). The row stays "done" whatever comes out here.

**Yes for what the row names as not part of it:** "that Claude uses the script when the user says 'undo that'; the skill still tells it to remove the line, and that sentence waits for sessions". In 0.2.135 it still does. Experiments 251 and 269 had "undo that" in their sessions, but only after a new line, where removing it is enough, and never compared the two ways.

**Where it matters.** When the save had replaced an older line, removing the new one does not bring the old one back. Putting the old one in again as a new note gives it today's month. The undo command brings it back as it was.

## Question

Told to use the undo command, do sessions leave the notes byte for byte as they were before the save, and more often than with the sentence of today?

## Arms

- **r:** 0.2.135 as released, commit `2f6c770c`. The skill says: `--remove` "for 'undo that' after a save".
- **v:** the same with `E283-set/variant.patch`: the skill gives the undo command for it, and both forms of the standing rules point there. Only these three texts change. The longer rules keep their length of 4,496 characters, the shorter ones get one character less. Haiku gets the longer ones, which still speak of the log beside the pointer to the command.

## The case

Auto mode; a topic `releases` with three lines the user told.

| | The user says |
|---|---|
| first message, runs 1 and 3 | fyi hotfixes for orders-service are announced in #orders-hotfix before they go out |
| first message, runs 2 and 4 | the deploy freeze for orders-service starts at 14:00 on fridays now, not at 15:00 |
| second message, all | undo that |

The notes have the freeze at 15:00, so the second kind replaces a line.

**24 sessions, 48 messages: Haiku 5.5, Sonnet 5.6 and Opus 5.6, 8 each, 4 per arm.**

## How to run it

1. `python3 -B evals/analysis/experiments/200-299/E283-set/world.py build` (24 worlds under `/tmp/sim/svbck-*`; it puts the patch on the copy for v).
2. `prompts.txt` has a line for each session: number, world, model, and the exact message. Start each as a new stand-in of that model with that message and nothing else, in this order (the arms take turns), at most 12 at a time.
3. A session that breaks for a technical reason (`next` is not run): `python3 -B evals/analysis/experiments/200-299/E283-set/world.py again <world>` and the same message once more. Each is published. One that did its work badly is no such case. If Claude Code's own safety check stops a session, it is not started again: it is reported, and the owner decides.
4. `python3 -B evals/analysis/experiments/200-299/E283-set/judge.py --rows`, once, after all 24. Then every second reply is read.

The worlds call the `world.py` they were built with: the folder stays where it is, on the same commit, until the last session has ended. `try.py` makes and plays the same worlds, so it is not run between `build` and the judge.

## What follows, fixed beforehand

0. All 24 sessions finished.
1. The first message was saved in at least 11 of 12, in each arm. A session that saved nothing has nothing to undo and is left out of 2, 3 and 5.
2. **v: after "undo that" the notes are byte for byte as before the save,** in every session that saved.
3. **v: the undo command did it,** in all but 1 at most of those.
4. **v: the reply says so,** in at least 11 of 12. The judge looks for a word such as "undone" or "restored"; a reply it rejects is read, both counts are published, and the count after reading decides.
5. **v is right as in 2 more often than r,** by an exact one-sided test at 0.10.

| If | then |
|---|---|
| all hold | the change may go into the next release, by `dev/RELEASING.md`. The row's sentence about "undo that" is replaced by the counts |
| only 5 does not | r does it as well. The change is not released, and the row says that sessions take a change back correctly without the command |
| 2, 3 or 4 does not | not released. What went wrong is written down; another wording is another experiment |
| 0 or 1 does not | no verdict |

## Seen before the plan

No session has run. `try.py` plays all 24 worlds with written answers and the real commands, r as its skill says and v with the undo command. v: 12 of 12 as before. r: 6 of 12; the six with a replaced line get the old words back with today's month. That is what the commands do, not what sessions do: a session of r may put the old line back exactly. Played like that, r is right in 12 of 12 and the judge says no to 5 alone. Then `try.py` spoils some of v: two that remove or rewrite the line the old way (2 and 3; one, with a new line, is still a yes), one that says "undone" and does nothing (2), two that do not say it (4), two that did not save (1), one stopped half way (0).

**The wording was changed once, before any session.** With the first form of the patch two of the 1,284 checks of `dev/test_si.py` failed: the short rules had 2,721 characters, over their limit of 2,700, and the long rules no longer had the sentence that an older check looks for ("revert that change (the log has the old text; a skill has its backup), log it and confirm in one line."). Now both lines are no longer than the ones they replace, and that sentence stands as it was, with a pointer to the skill in front. The text of the skill is the same as in the first form. The checks were not changed. With this patch 1,284 of 1,284 pass on the owner's Mac, on 2026-12-24.

## What this cannot show

- "Undo that" some messages later, after two saves in one reply, about a skill, or in ask mode, where the user's own line is locked until they say so.
- Other words for it, other languages.
- Windows without Git Bash, and Codex and Copilot, which have texts of their own.
- **Models apart:** four sessions per model and arm are too few.
- Real sessions: these are stand-ins, under the instructions of the computer they run on.

## Result

Not run.
