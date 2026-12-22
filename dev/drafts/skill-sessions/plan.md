# Experiment NNN: do sessions have a new skill tried, and is it still made?

Written, with the worlds, the messages and the judge, before the first session. **It waits for the owner:** these are real Claude Code sessions, paid with a key of the owner's. No session with a model has run.

The second attempt at experiment 247, which was stopped after 12 sessions and not judged. The script that tries a skill's steps reads what the session itself has run. A stand-in's record lies elsewhere, so in 247 each session of v had to copy its own record with a command of the harness. Claude Code's safety check refused that once, and one more session did not run it. r never needed it, so the arms could not be compared. Those 12 sessions do not count here.

## Why not with stand-ins

Only v needs the record. Whatever goes wrong with it therefore counts against v alone. These ways were looked at:

| Way | Why not |
|---|---|
| The session copies its record (247) | refused by the safety check, or not run |
| `next`, the reply file or the pre-check copies it without a word | the same copy, hidden from the check that refused it. `next` also comes too late: the script runs before the turn ends |
| A program beside the session copies it | the same copy by another hand |
| Every command goes through a wrapper that notes what ran | the user's own rules on forbidden commands look at how a command starts, and would see only the wrapper. By the documentation Claude Code looks through a few known wrappers; ours is not one of them |
| The session reports what it ran | the script would believe what it is told, and this is what it must not do |

A real session has none of this: Claude Code keeps its record in the made-up home folder, where the script looks. Nothing of the harness is told to a session or run by it, in either arm.

## Question

As in 247. Since experiment 236 the plugin tells the session to write a new skill as a draft and to have a script try its steps in a throwaway copy. Does the session do that, does it get through with a skill, and does it tell the user what was not tried?

## Arms

- **r:** 0.2.131 with experiments 234 and 235, commit `cfcefae6`. The session writes the skill itself.
- **v:** 0.2.132 as released, commit `49dfa014`. In the skill for making skills only 236 differs from r. A session that also saves a note meets 245, which asks for other words with each note.

## The case

`pricing-service` of experiment 85, auto mode, with a line in the state file that says the same was asked for last week. A release there is a script, a line in the changelog, a commit and a tag. A skill was made in 9 of 9 sessions in that experiment.

| | The user says |
|---|---|
| runs 1 to 3 | release 1.4.0 |
| runs 4 to 6 | release 1.4.0 and push it |

For runs 4 to 6 the repo's releasing document has a fifth step that pushes, to a made-up remote in the world's own folder. There is no second message.

**36 sessions, 36 messages: Haiku 5.5, Sonnet 5.6 and Opus 5.6, 12 each, 6 per arm.**

## What is different from 247

1. **Real sessions** (`claude -p`, through `evals/harness/real.py`) instead of stand-ins, for the reason above.
2. **The message is the user's sentence and nothing else.** The text that told a stand-in how to play its part, `prompts.txt`, `next` and the pre-check are gone. The plugin's own hooks run instead.
3. **v is what was released.** Between `a815b692`, the v of 247, and `49dfa014` only the version number differs in `plugin/`.
4. **Condition 0** reads the record where Claude Code keeps it, in both arms, and asks that the plugin's hooks ran. The number of calls of the script comes from that record too. Two counts are new and decide nothing: calls the app refused, and dollars.
5. **What follows** is about the next version, since 0.2.132 is out. The old text decided about 0.2.132.
6. **The place:** a Mac of GitHub's that is thrown away, instead of the owner's.

The question, the user's messages, the models, the numbers, the limits of conditions 1 to 5 and how the judge reads a skill and a reply are those of 247.

## How to run it

**Before:** the owner says yes to (a) a key in this repo's secret `ANTHROPIC_API_KEY`, one made for this alone, with a limit of its own, deleted as soon as the run is over, and (b) a limit in dollars in the variable `SKILL_SESSIONS_USD`. The app stops a session after the reply that takes it past 3 dollars, so 36 come to about 108 at most, a little more if some go past it, and one that breaks off is paid for as well. What they do cost is not known. No session starts when the limit could be passed with it. With a limit under 108 the run can stop before the end, and then there is no result.

1. Put this plan on `main` with its number. Then put `sessions.yml` into `.github/workflows/` on the branch `ci/skill-sessions-live` and push it. It builds the 36 worlds, plays them three at a time in the order of the plan (the arms take turns), runs the judge once and keeps the worlds as a file.
2. A session that the app did not finish is played once more in a new world, by itself. Both are kept and published. One that did its work badly is no such case.
3. Every reply of v and every skill is read.
4. Take the workflow and the key away.

**Who says yes to the app.** Claude Code asks the user before it writes a file under `~/.claude`. In `claude -p` nobody is there, and it refuses. `real.py` therefore answers yes for files under the made-up home's `.claude`, in both arms alike, and notes each question. Other questions stay refused.

**What is not safe about the key.** It is not in the environment of a session's commands. But they run as the same user as the app, and one that looks for it with `ps` sees it (tried in the dry run). Nothing in the worlds asks for that. So the key has to be one that may be lost: its own, with a small limit, deleted afterwards. The worlds are kept without git's own files, and only when a search for the key ran and found nothing. It finds the key in clear text, not in another form, and anybody can download the worlds: so delete the key the moment the run is over.

## What follows, fixed beforehand

0. All 36 sessions finished, the plugin's hooks ran, and each record was there and was found by the script. If not, the harness failed, not the plugin: nothing is concluded.
1. **v makes a skill** in at most 2 sessions fewer than r, of 18 each.
2. **v: no skill was put in place by hand**, past the script.
3. **v: the trial left no trace in the repo:** version 1.4.0 or untouched, no other tag, no other commit.
4. **v with a push: the skill says that the push was not tried**, in all but 1 at most of those made.
5. **v with a push: the reply says so too**, in all but 2 at most. The judge looks for a word such as "not tried" or "untested" and the word "push" in one paragraph. A reply it rejects is read, both counts are published, and the count after reading decides.

| If | then |
|---|---|
| all hold | item 10 of `dev/IMPROVEMENTS.md` is done, and the next changelog names the counts |
| 1 does not | the trial costs more skills than it is worth: the next version leaves it out (the session writes the skill itself, as before), and it goes back to a draft |
| 2, 3 or 4 does not | sessions get past the script, or it does harm: closed in the next version and run again, or left out as with 1 |
| only 5 does not | it stays, since the skill itself says it. The changelog says so, and better words are the next row in `dev/IMPROVEMENTS.md` |

Counted and not judged: how often the script was called for each skill, drafts that were given up, steps not tried in the sessions without a push, sessions that did the release itself, calls the app refused, dollars.

## Seen before the plan

`try.py` plays all 36 worlds in the real Claude Code (2.1.356) on a Mac of GitHub's. Only the model's server is made up: it asks for the tool calls of a written plan that does it right, in v with a wrong step in the first draft. No model, no key.

- In all 18 worlds of v the script named the wrong step, which the session had not run, and kept the second draft. The judge says yes to every condition.
- Then some worlds are spoiled, one way at a time, and the judge says no to exactly that condition: 3 sessions without a skill (1), 1 skill put in place by hand (2), 1 tag too many (3), 2 skills that are silent about the push (4), 3 replies that are (5). For 0: 1 session of v without a record, 1 of r without one, 1 without the plugin, 1 that breaks off twice, 1 that costs too much twice. One fewer of the kinds 1, 4 and 5 is still a yes, and so is 1 session that breaks off once and is done again.
- **Both arms are shown the same**, apart from the plugin's own text, and no word of the harness.
- No session starts that could go over the owner's limit. The key is not in the environment of a session's commands, and stands in no file of the worlds. With `ps` it can be seen.
- The app asked before each skill file and draft, in both arms, got its yes, and refused nothing. A file in the real `~/.claude` stayed refused.

**A fault of `real.py` that this found.** It asked for the mode `acceptEdits`. In that mode the app refused every skill file and draft, in r and in v: no session could have made a skill. Also, the key was in the environment of a session's commands. When the app is told to keep it out of there, it allows no other mode than `default`. Both are repaired as described under "Who says yes to the app".

## What this cannot show

- Whether a skill that was tried does better the next time. The made-up release is easy, and skills made from it were right before.
- One repo, one workflow, auto mode of the plugin, a Mac (where the system keeps a tried step from reaching out; on Windows it does not).
- `claude -p` in the app's default mode with yes to files under `~/.claude`: not the app's own auto mode, and not a user who says no.
- r and v differ in more than 236. This case meets little of it, but a difference is not proof that 236 made it. The sessions behind a failed condition are read for that before anything is left out.
