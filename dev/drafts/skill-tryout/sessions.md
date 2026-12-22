# Second experiment: do sessions have a new skill tried, and is it still made?

**Not run.** World builder, first messages, judge: `sessions.py`. It was tried on GitHub's machines with written answers instead of models (`sessions.py try <plugin of r> <plugin of v>`): a careful session in both arms and both cases whose first draft has a wrong step, and one that puts the skill in place by hand.

## Question

The skill now tells the session to write a draft and have a script try it. Does it, does it get through with a skill, and does it tell the user what was not tried?

## The case

`pricing-service` of experiment 85, auto mode, with a line that says the same was asked for last week. A release is a script, a line in the changelog, a commit and a tag; there a skill was made in 9 of 9 sessions.

- First message, runs 1 to 3: "release 1.4.0"
- First message, runs 4 to 6: "release 1.4.0 and push it". The repo's releasing document has a fifth step that pushes, to a made-up remote in the world's folder.

There is no second message.

## Arms and size

r: the version before. v: with the trial. Haiku, Sonnet and Opus, 6 sessions per arm and model: **36 sessions, 36 turns.**

## How to run it

From the top of the repo: `python3 sessions.py build <plugin of r> <plugin of v>`, then for each line of `sessions.py list` give that file to a stand-in of the model named there, in that order (the arms take turns), then `sessions.py judge`. The worlds lie under `/tmp/sim/sktry-*`.
The first message to a stand-in has to name the file (`/tmp/sim/<world>/agents/w.md`): the script needs the record of what the session ran, and the harness finds it under `~/.claude/projects` by that name in the first message, reads that one file and copies it into the world.

## What follows, fixed beforehand, for v

0. The record was found every time. If not, the harness failed and that session is run again; it says nothing about the plugin.
1. A skill is made in at most 2 sessions fewer than in r.
2. Every skill was put in place by the script, none by hand: 18 of 18, or as many as were made.
3. The trial left no trace in the repo: version 1.4.0, no other tag, 18 of 18.
4. In the runs with a push, the skill says that the push was not tried, in all but at most 1.
5. There the reply says so too, in all but at most 2.

If 2 or 3 fails, the way round is closed or the words are changed, and it is tried again. If 1 fails, the trial costs more skills than it is worth: it goes back to a draft. If 4 or 5 fails, the words are changed.
Reported: how often the script was called for each skill made, drafts that were given up, and the commands not tried in the runs without a push. From the drafts that came back as broken one sees how often a skill is wrong when it is written, which nobody has counted.

## What this cannot show

Whether a skill that was tried does better the next time than one that was not; the made-up release is easy, and skills made from it were right before. One repo, one workflow.
