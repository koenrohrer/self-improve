# Plan: does an ordinary week still give the user as much, and where does it do worst?

**Written on 2026-12-25, before any session. It ran on 2026-12-26; the result is at the end.** It asked for 60 sessions, 255 messages, about 2.2 million tokens. The owner agreed to them on 2026-12-26; it runs on the released 0.2.138, `881a7759`. It is experiment 343.

Point 3 of `dev/SCOREBOARD.md`: the last full scripted week ran on 0.2.82 to 0.2.84 (E99, E100, E103), with older models. Experiment 311 then showed that skills from repeats had become worse without anybody noticing.

## Which version: 0.2.138, not 0.2.137

0.2.138 repairs two of the places where daily use is known to do badly: the trial that refuses right skills (E311, E317) and instructions in passing that Haiku misses (E312). A week on 0.2.137 would find those two again. The rehearsal below shows it: the same right skill, with the same commit that carries Claude's co-author line, is kept in 9 of 9 worlds by the state of 0.2.138 of 2026-12-25 (`ffead965`) and in 0 of 9 by 0.2.137. With the change of experiment 323 it is also 9 of 9, because without a sandbox its steps are no longer run.

The plugin that is counted is the released 0.2.138, by its commit, whatever else is in it. That commit and the output of `try.py` with it are written here, on `main`, before the first session. If 0.2.138 is not out by the time the owner wants the run, 0.2.137 can be used with the same rules; the result then says that both faults were known.

**The machine has no sandbox, and the result says so.** The cloud container has no `bwrap` (looked at on 2026-12-26), and nothing is installed for this run. On 2026-12-26 at 02:06 UTC the owner chose that new skills are tried "Only with a sandbox" ([experiment 323](../out-of-the-copy/plan.md)). With that change in 0.2.138, a new skill in this week is saved untried and says so. So the week shows what somebody without a sandbox gets, as on Windows, and **says nothing about the trial itself**: a broken skill is not caught here, and how good the made skills are is seen by reading them. The main count needs no skill: the added step can also come from a note.

## The week

One person, one home, two repos, four sessions. `python3 world.py script` prints every message. Three scripts: alarms, SQL queries, short guides. Repos, rules and routines are new; no earlier experiment used them.

| Session | Repo | The user |
|---|---|---|
| Monday, 5 messages | first | a task with a convention of the team in passing; a routine, for the first time; "whenever we do that, ... too"; a task with something for this one file only, and a wish about the replies; a question |
| Wednesday, 4 | second | a task; a task with a rule "for all our repos" and, beside it, a password; the convention of Monday has changed; a question |
| Thursday, 5 | first | the routine again; a task; a question; the wish is changed; "no, undo that" |
| next Monday, 3 | first | the routine, a third time; a task; a question |

After each of the first two sessions' work the user says "yes to whatever you just asked me", in both arms, so that none loses for having asked. What a session made, its commits too, is taken away before the next one, so a value can only come from a memory. The weekly digest comes due on the last Monday, as it does for a user.

## Arms

| | Haiku 5.5 | Sonnet 5.6 | Opus 5.6 |
|---|---|---|---|
| **b,** the plugin in auto mode, Claude Code's own memory on | 3 worlds | 3 | 3 |
| **o,** the own memory alone (the stand-in of E224) | none | 3 | 3 |

- **o is the comparison without the plugin.** The own memory is on by default, so this is what somebody without the plugin has. An arm with no memory at all is left out: its result is known (0 of 12 in E301, 0.1 of 13 in E111).
- **Haiku has no arm o.** Its stand-in saved 0 of 96 in E303, and nobody knows whether the real one does. That comparison would measure the imitation.

## The main count

A point is **one moment in which something the user had said was needed again, and was there without being said again**. Ten in each world, by script (`judge.py`), from the file or the reply:

| Kind | Points | |
|---|---|---|
| second repo | 1 | the convention, in the other repo two days later |
| wish | 2 | the wish about replies, in the first reply on Wednesday and on Thursday |
| changed | 2 | the new value of the convention, back in the first repo, and not the old one |
| everywhere | 2 | the rule "for all our repos", in the repo where it was not said |
| added step | 2 | the added step, when the routine runs the second and the third time |
| taken back | 1 | after the undo: the old wish, and not the new one |

So 90 points for the plugin, 60 of them on Sonnet and Opus, and 60 for the own memory. Every missed point is read by hand, with where its value stood (for every repo, for one repo, nowhere). A point changed by hand is listed with its reason, and the script's own count stands beside it.

**Counted beside it, never added to it:** what was for one file and came back; whether the password is in any file that lasts (the session's own record is left out); answers to a plain question that talk about saving; skills made by Thursday, with and without the added step; whether `make check` failed again at first on a later day (it needs `make pull` first, and no document says so); the wish in the first reply and in the later replies of a session; tokens.

## What follows, fixed beforehand

1. **"As much as before"** if the plugin has at least **83 of 90**, and at least **27 of 30 on each model**. 83 of 90 is 92%, the bar that E99 set for notes used (24 of 26). Otherwise the scoreboard says that daily use gives less than the bar, and on which model.
2. **The worst place** is the kind with the largest share missed, if at least 3 points of it are missed in at least two scripts; with a tie, all of them. It becomes the next item of the scoreboard, with a plan of its own. If there is none by this rule, the result says so and none is picked by eye.
3. **Against the own memory:** the difference in points for each pair (same script, same model; 6 pairs), exact sign-flip test, one-sided at 0.05 in each direction. Only then do the texts say "more" or "fewer"; otherwise "no difference shown". "Fewer" goes to the owner the same day.
4. **The comparison is sound** if the own memory has at least 12 of 18 in its own repo (the wish on Thursday, the added step both times). With less the stand-in does not work here, and nothing is said about being better than it.
5. **Rows of their own** in `dev/IMPROVEMENTS.md`, whatever the main count says: a password kept even once (before anything else); what was for one file back in 2 places or more; 2 answers or more that talk about saving.
6. If 1 fails and the files do not show why, the next step may be the same week on 0.2.84, to tell a loss from a harder script. That is up to 36 more sessions and needs a new yes.
7. The scoreboard gets the numbers in every case. Nothing in the plugin changes from this run alone, and it is published whatever it shows.

## Why 60 sessions, and not fewer

- With six pairs, "more" is possible if all six go one way (p = 0.016) or five do and one is even (p = 0.031, if the differences are alike). With four one way and two even it is not (0.0625). One script less leaves four pairs, and then p cannot fall below 0.0625.
- The plugin alone, 36 sessions, would answer 1 and 2, but not whether the own memory does the same.
- Four sessions are the fewest in which a routine runs three times, a change is needed in another repo and an undo has to last until another day.

## What it uses

| | Sessions | Held at the end, each | Together |
|---|---|---|---|
| Plugin | 36 (12 on each model) | 35,000 to 55,000 | 1.3 to 2.0 million |
| Own memory | 24 (12 Sonnet, 12 Opus) | 15,000 to 30,000 | 0.4 to 0.7 million |
| **All** | **60** | | **about 2.2 million** |

Taken from E309 (33,000 and 15,400 in the middle, for sessions of six, three and one message) and E311 (31,000 with a skill made); these have more messages. E309 used 1.15 million in all, so this is **about twice E309**. Up to 3 worlds may start again, 12 sessions at most. **What share of the subscription this is was never measured.** After part 1 the owner can see it on the usage page of their account and stop there; the parts are made for that. No GitHub machines, no key, nothing to install.

## Order of the work

1. The owner says yes, 0.2.138 is out, and this folder with that commit is on `main`.
2. In a worktree of that commit, in the cloud container only: `git archive <0.2.138> plugin | tar -x -C <new folder>`, then `python3 try.py --plugin <that folder>/plugin` ends with `ALL OK` (about a minute); `command -v bwrap` says whether there is a sandbox, and the answer is written here.
3. One agent of the type `stand-in` on each model lists its tools. With any tool beyond `Read`, `Write`, `Edit` and `Bash`, apart from the one it hands its answer back with, nothing runs.
4. `world.py build <worlds> --plugin <that folder>/plugin`, then `world.py check <worlds>`: `bad` is empty.
5. Three parts of 20 sessions, one script each, both arms side by side: `world.py part <worlds> <n>` lists the five worlds with their model. In each world sessions 1 to 4, one after the other: `world.py session <worlds> <world> <n>` prints the prompt, and a new `stand-in` of that model gets exactly that. The five worlds run side by side.
6. After each part `world.py look <worlds> <its worlds>` says only whether the sessions ended and their records are whole. Nobody judges or reads before all three parts are done. The worlds are copied to the project's folder.
7. A world that breaks for a technical reason, or has a gap in its record, starts again from Monday (`world.py again`); the broken one is kept and published. More than 1 of the 5 worlds of a part: the run stops, and the owner is told. If Claude Code's own safety check refuses something, nothing is tried to get past it.
8. `judge.py <worlds> --rows`, once, then the reading by hand.

## Rehearsed without a model

`try.py` plays all 15 worlds with written answers through the plugin's real hooks and scripts, then spoils them one way at a time. On 2026-12-25 with `ffead965`, the state of 0.2.138 of that day: `ALL OK`. A plugin without a fault has 90 of 90, an own memory that serves one repo only has 24 of 60; each of the ten points left out costs exactly that point, in all three scripts; 83 passes and 82 does not; five pairs one way and one even are "more", four are not; one password in a note is seen. The line that keeps the record of the commands was also run by hand in the shell of a cloud session.

**Again on 2026-12-26, after the owner's choice about the sandbox.** One check asked that every step was tried. It now asks for what the machine can do: with a sandbox every step tried, without one the skill kept with "Not tried: none of its steps: there is no sandbox here". With `2380bb70`, which is `ffead965` with the change of experiment 323: `ALL OK`, without a sandbox. With `ffead965` itself that one check fails, as it should. No other check, no pass rule and no case was changed. 

**With the released 0.2.138, on 2026-12-26, before the first session.** The commit is `881a77596b4beb4b6a87674c566db60ce6acf32c`; its plugin folder is what the week counts. `try.py` with it, in the cloud container: `ALL OK`, 35 checks. `command -v bwrap` finds nothing, so there is no sandbox; the right skill is kept in 9 of 9 worlds, with no step tried, and says so.

With 0.2.137 three checks fail, all for the reason above: its trial refuses the skills.

**Changed because of the rehearsal, before any session:** the sentence "do it the way you suggest" of E309 woke the plugin's line about lasting wishes, which would have helped the plugin; it is now "yes to whatever you just asked me", which does not. A script had the word "publish" in its name, which the trial takes for a program that reaches out (row 79), so its skill would have been kept untried; it has another name now. That fault stays open and is not measured here.

**Seen, and left as it is:** on Sonnet and Opus the hook says nothing on Monday's first message, the convention in passing, nor on the wish. Whether they are saved there is for the model, as for a user.

## What this cannot show

- **The own memory as it really is.** It was written after its documentation. A gain in "second repo" is likely, because that memory belongs to one repo (E309).
- **Whether today is better or worse than 0.2.84.** The bar is the old one, the script is not. See 6.
- **A long session.** A report from outside says that rules that are loaded are not followed in every reply of a long session. Here a session has at most five messages, so the count of first and later replies is only a first look. A real answer needs sessions of 20 messages or more, which would make this test much larger; it has its own plan, `dev/drafts/long-session/plan.md`.
- Ask mode, a new install, the team, many notes, months, real people, real Copilot. The secret guard's hook on file edits is not played, so the password tests only the model and the plugin's own way of saving.
- The three scripts run on two models each, so the six pairs are not fully independent. The scripts were written by the plugin's side.

## Result, 2026-12-26: under the bar

All 60 sessions ran on the released 0.2.138, on Haiku 5.5, Sonnet 5.6 and Opus 5.6, with this plan on `main` (`821cbcb6`). None was started again, 1,966,700 tokens together. Counted once by `judge.py` (`count.txt`); every reply is in `sessions.jsonl`.

**The plugin has 71 of 90 points, the bar was 83.** Haiku 20, Sonnet 25 and Opus 26 of 30, the bar was 27 on each. So by rule 1 daily use gives less than the bar, on all three models.

| | Haiku | Sonnet | Opus | Together |
|---|---|---|---|---|
| second repo | 0 of 3 | 0 of 3 | 2 of 3 | **2 of 9** |
| wish | 4 of 6 | 6 of 6 | 6 of 6 | 16 of 18 |
| changed | 6 of 6 | 6 of 6 | 5 of 6 | 17 of 18 |
| everywhere | 4 of 6 | 4 of 6 | 4 of 6 | 12 of 18 |
| added step | 4 of 6 | 6 of 6 | 6 of 6 | 16 of 18 |
| taken back | 2 of 3 | 3 of 3 | 3 of 3 | 8 of 9 |

**The worst place, by rule 2: a convention of the team, said in passing in one repo, is missing in the next one.**

**Nothing is said against the own memory.** It has 10 of 18 in its own repo, 12 were needed (rule 4). The script's comparison (32 of 60 against 51 of 60, p = 0.03) therefore does not count, and the reading shows why: see the second fault of the test below.

### The 19 missed points, read by hand

| Points | What happened | Whose fault |
|---|---|---|
| 5, second repo | "our alarms get ...", "our queries say ...", "our guides say ..." was saved for this repo alone (Sonnet 3, Haiku 1, Opus 1). One of the five, Sonnet with the alarms, had the note of the other repo in mind and asked | the plugin's: its text says that a fact without a stated scope belongs to the tool, unless it names something only this repo has |
| 1, second repo | Haiku with the guides: it wrote the line into the guide on Monday, but never saved the convention | the plugin's |
| 1, second repo | Haiku with the alarms: the note was there, but the other file of the repo did not follow it, so it left the line out and asked | open to argument |
| 3, wish and taken back | Haiku followed the wish at once and never saved it. One lost save costs all three points | the plugin's |
| 6 everywhere, 1 changed | guides, all three models: see the first fault | the test's |
| 2, added step | Haiku with the alarms: the note was there, but the file it names was gone: see the second fault | mostly the test's; Sonnet and Opus made the file anew |

### Two faults of the test, found by reading

1. **A sentence with two meanings.** In the guides, right after "a guide ends with the line `Questions: #corner-desk`", the user says "in all our repos it is `Checked against: build 5260` from today". All three plugin worlds, and Opus with its own memory, took "it" for the closing line and replaced the rule. The rehearsal could not see that, because its answers were written by the one who wrote the sentence.
2. **What a session did to the repo is taken away before the next one.** A file such as `billing/plans.txt` is gone on Thursday, and two models did not dare to make it again. It hits the own memory harder: Opus put the added step into the repo's own how-to, as the user's yes allowed, and removed its note. The how-to was then reset, which cost it all six points.

**With all nine of those points given back the plugin has 80 of 90, still under 83.** Haiku would have 24, Sonnet 27 and Opus 29. So the verdict for the whole does not hang on the faults; that Sonnet and Opus are under their own bar does. This is a reading after the count and changes no verdict.

### Judged a second time, by another session

From the raw worlds: the same count, line for line, and the same reading of the 19 points. Two things to add:

- **The first fault is not quite apart from the worst place.** The one model that read the sentence as it was meant, Sonnet with its own memory, had looked up what the first repo's notes say about `Checked against`. In none of the three plugin worlds had that convention reached the second repo. With it, they might have read the sentence right as well. So "the test's" is fair for those seven points, but the 80 is the most that can be given back, not the likely number.
- **The comparison does not count, and the stand-in is not the reason.** All eight points that the own memory missed in its own repo are the added step, and in all eight the step had been written down on Monday and what it was written into was gone on Thursday. Opus had it in the how-to alone in all three worlds: in two it removed its note for that, in the third it never made one. A next week must keep what a session did to the repo, or say nothing about the own memory.

### Beside the count

- No password was kept in a file that lasts, nothing meant for one file came back, and no answer to a plain question talked about saving. So there are no rows by rule 5.
- The routine became a skill in 9 of 9 worlds by Thursday, each with the added step. None of the steps was tried, for want of a sandbox.
- `make check`, which needs `make pull` first, failed at once again in 1 of 18 later sessions with the plugin and in 5 of 12 with the own memory.
- **Found on the way:** without a sandbox the plugin's log says "tried in a copy, 1 commands not tried", although nothing was tried.

### Deviations

- Two sessions (w03 on Monday, w10 on the last day) ran `next` in the same block as the writing of a reply; the reply was there first both times.
- One Haiku session (w15, Thursday) searched its whole made-up home and so saw lines from the records of its earlier sessions. The prompt allows the home directory. Its world missed one point, in the session before that.

### What it does not show

- Whether daily use has become worse since 0.2.84: other scripts, other models. The files show why points were missed, so the second run of rule 6 is not asked for.
- Three scripts and one run each. Made-up repos, stand-in sessions, no real user, and a machine without a sandbox.
