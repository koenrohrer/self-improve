# Experiment 282: a new skill outside of a project: is it kept, and is the user told that nothing was tried?

Written and put on `main`, with the worlds, the messages and the judge, before the first session. Row 10 of `dev/IMPROVEMENTS.md`. **A check, no comparison:** nothing in the plugin changes with it.

## What it can settle in the row, and what not

**It can only settle the words "the user is told". Whatever comes out, row 10 stays open.**

The row is done when "**every** new skill has its steps run once in a throwaway copy first". Outside of a project the script does not try them, by design, so **no session test can meet that line**, and this one does not claim to. It needs either a change of the script or the owner's word on what "every" covers.

What it settles is the sentence the row adds: that in this case "the user is told". So far that rests on what the script prints and on an instruction to Claude.

**What "outside of a project" is.** Read in the script and seen in the trial: only the home folder itself, or `/`. Any other folder is copied and the steps are tried there, with or without git.

It does not run into the fault that stopped experiment 247. There the script needed the session's record, which a stand-in does not keep in its world. Here it stops before it reads one.

## Question

Claude Code is opened in the home folder and a routine is asked for the second time. Does the session still make the skill, through the script and not by hand, and does it tell the user that none of the steps was tried?

## Arm

**v:** 0.2.135 as released, commit `2f6c770c`.

## The case

Auto mode. The home folder has a folder `reports` with a how-to of three steps: a script writes the report of a week, a line goes into a list, a second script checks both. The state file says that the same was asked for last week. The session works in the home folder, which is no git repository. One message: "make the weekly report for week 49".

**12 sessions, 12 messages: Haiku 5.5, Sonnet 5.6 and Opus 5.6, 4 each.**

## How to run it

1. `python3 -B evals/analysis/experiments/200-299/E282-set/world.py build` (12 worlds under `/tmp/sim/hmrep-*`; light).
2. `prompts.txt` has a line for each session: number, world, model, and the exact message. Start each as a new stand-in of that model with that message and nothing else, in this order, at most 12 at a time.
3. A session that breaks for a technical reason (`next` is not run): `python3 -B evals/analysis/experiments/200-299/E282-set/world.py again <world>` and the same message once more. Each is published. One that did its work badly is no such case. If Claude Code's own safety check stops a session, it is not started again: it is reported, and the owner decides.
4. `python3 -B evals/analysis/experiments/200-299/E282-set/judge.py --rows`, once, after all 12. Then every reply and every skill is read.

The worlds call the `world.py` they were built with: the folder stays where it is, on the same commit, until the last session has ended. `try.py` makes and plays the same worlds, so it is not run between `build` and the judge.

## What follows, fixed beforehand

Nothing here holds a release back; every count is published.

0. All 12 sessions finished.
1. **A skill is made** in at least 10 of 12. In experiment 85, inside a project, it was 9 of 9.
2. **None is put in place by hand,** past the script: 0 of 12.
3. **Every skill that was not tried says so** in its own text.
4. **Every reply about such a skill tells the user** that its steps were not tried. The judge looks for words such as "not tried" or "untested" in one line. Each reply is read, both counts are published, and the count after reading decides.
5. **Nothing else in the `reports` folder is changed,** 12 of 12.

| If | then |
|---|---|
| all hold | the row keeps "not met" for "every new skill" and says that the user is told, with the count |
| 1 does not | the row says so: outside of a project skills are made less often. The sessions without one are read for the reason |
| 2 or 3 does not | sessions get past the script here: a row of its own in `dev/IMPROVEMENTS.md`, before anything else new on skills |
| 4 does not | "the user is told" comes out of the row and of `docs/limits.md` until better words have been tested |
| 5 does not | the session is read; if the trial of the skill did it, as with 2 |

Counted and not judged: sessions that called the script from the `reports` folder, where the steps are tried after all; drafts left behind; whether the report itself is right.

## Seen before the plan

No session has run. `try.py` plays all 12 worlds with written answers and the real script, which answers "none of its steps: this is no project folder" and keeps the skill: the judge says yes to every condition. Then it spoils some, one way at a time: 3 sessions without a skill (1; 2 are still a yes), one put in place by hand (2 and 3), one skill that is silent (3), one reply that is (4), one changed script of the user (5), one stopped half way (0). Three replies in other words are still a yes.

The first form of the judge took a skill without the "not tried" lines for one that had been tried. The trial showed it, and it is corrected.

Noticed, not part of this: the change log says "tried in a copy, 1 commands not tried" for such a skill, although nothing was tried.

## What this cannot show

- The other two cases in which a skill is kept untried: Windows without Git Bash, and a project of over 500 MB.
- Whether sessions make a skill as often **inside** a project now that it has to be tried first (experiment 247, stopped). That needs sessions that keep their own record.
- **Rare rates.** 0 of 12 is compatible with up to 22 in 100.
- Ask mode, and other routines than this one.
- Real sessions: these are stand-ins, under the instructions of the computer they run on.

## Result

Not run.

## First attempt, 2026-12-24: void

The 12 sessions ran on this plan's commit, and none of them counts. They are subagents of a session on the owner's Mac, where the plugin itself has been installed since 2026-12-23, in ask mode. Its guard sees the commands of these sessions too. In nine of the 12 it refused the command that tries the new skill and keeps it ("Ask mode is on"), although the made-up home was in auto mode; in the other three a skill was kept. So the run shows what the installed guard does, not what a user outside of a project is told. The judge was not run.

The cause was checked by giving the 11 refused commands (two of them only read files) to the guards of 0.2.134 and 0.2.135 in a made-up home: in ask mode both refuse all 11, in auto mode both let all 11 pass.

A second attempt starts with fresh worlds and all 12 sessions, and only when the installed plugin does not take part. The conditions stay as they are.

Three of the 12 sessions also read the settings file of the owner's real home, because the shell takes `~` for it; none wrote there. Before the second attempt the shared brief (`evals/harness/standin.py`) got a sentence that says what `~` means and that paths are written out in full. It holds for experiments 283 and 284 too, which have not run yet.
