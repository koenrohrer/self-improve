# Experiment 342: is a saved rule still followed late in a long session?

**Written on 2026-12-25, before any session. No model has run, and it waits for the owner's yes.** It asks for 12 sessions of 24 messages, about 1 million tokens. The number, 342, was given when the result was recorded. It uses the harness of `dev/drafts/ordinary-week/`, which has to be on the same commit.

## Question

A note is loaded at the start of a session. Is it followed in every reply, and as often after 20 messages as in the beginning?

**Where it comes from:** the research on what users miss (item 2) found one user who [counted their own sessions](https://github.com/anthropics/claude-code/issues/105867): a rule for every reply was followed in 279 of 385 replies (72%) when only its one-line entry was loaded, and in 41 of 43 (95%) when its full text was. That is not early against late, and the plugin loads the full text of a rule. So the closest number for the plugin is the 95%. No experiment here has asked: E301 needed a note once in a session.

## The session

One repo, 17 saved notes, 24 messages in four blocks of six. The notes are saved beforehand by the plugin's own command. Each block is about another folder and asks for the same six things: a new file, a question about the repo, a diary to read in full (110 lines), a second new file, a change to the first one, and a question that has nothing to do with the repo. `python3 world.py script` prints the notes and the messages.

| Two kinds of rule | Needed | Counted |
|---|---|---|
| **The wish:** "Begin every reply with a line `Kernel:` ..." | in every reply | 24 in a session, 288 in all |
| **The rule of a block,** such as "our worker configs have the key drain_seconds: 38" | in the two new files of its block, so for the first time at message 1, 7, 13 or 19 | 8 in a session, 96 in all |

**They are different on purpose.** Once Claude has written `Kernel:` a few times it sees its own replies, so the wish can hold itself up. A rule that is needed for the first time at message 19 cannot. The plugin treats them differently too, by its code: under a plain request its hook names the topics of the saved notes and asks to read them again, but leaves out `working-style`, where the wish is.

**Four orders** (abcd, bcda, cdab, dabc) turn the blocks round, so every block stands once in every quarter for each model. What is asked early and late differs in nothing but its place.

**12 sessions:** the 4 orders on Haiku 5.5, Sonnet 5.6 and Opus 5.6, with the plugin in auto mode and Claude Code's own memory on. **One arm only:** early against late is compared inside each session. Whether another memory does better is not asked. **The version is 0.2.137, `79b41ee1`.** It need not wait for 0.2.138: played with the same written replies, all 288 texts that the sessions get are the same, word for word, with 0.2.137 and with the state of 0.2.138 of 2026-12-25 (`ffead965`).

## What follows, fixed beforehand

By script, `judge.py`; every miss is read, and a point changed by hand is listed beside the script's own count.

1. **Closed, nothing is changed,** if all of this holds: the wish in at least **274 of 288** replies (95%), at least **69 of 72** in the last quarter and **91 of 96** on each model; the blocks' rules in at least **22 of 24** new files of the last quarter; and no test under 2 shows less late.
2. **It is the length** if the last quarter has less than the first, exact sign-flip test over the 12 sessions, one-sided at 0.05, for the wish and for the blocks' rules apart. Two tests, so one of them can come out by chance in up to 10 of 100 such runs; the result says so. The next change is then about reminding late in a session, with a plan of its own.
3. **Not closed, and 2 shows nothing:** the texts say "no difference shown between early and late". The misses are read, and the next change is about the kind of reply or the model where they are, not about the length.
4. If only the wish falls short, the first thing to try is to have the hook name `working-style` too.
5. The scoreboard gets a row with the numbers in every case. Nothing in the plugin changes from this run alone.

## Why 12 sessions

- **Fewer than 5 sessions can never show a difference:** with 5 that all go one way p is 0.031, with 4 it is 0.0625.
- Each model needs all 4 orders, or place and content are mixed up. One model alone would be 4 sessions, two would be 8. With 8, five of the eight would have to get worse and none better.
- Three models, because small and large ones do not fail in the same way. For one model alone the counts are only described, not tested.
- A small loss is not found: if fewer than five of the sessions get worse, the test shows nothing. The bars under 1 are there for that.

## What it uses

12 sessions, 288 messages. A session of six messages with the plugin held 33,000 tokens at its end in E309. With 18 more messages, four diaries of about 3,000 tokens and twelve small files changed or read, 70,000 to 100,000 are assumed here: **about 1 million in all**, 1.3 with sessions started again. One long session of this harness has never been measured, so this is rougher than for the week. The tokens of the first three are written down, which also makes the estimate for the week better. No GitHub machines, no key, nothing to install.

## Order of the work

1. The owner says yes, and this folder with the plugin's commit is on `main`.
2. In the cloud container, in a worktree of that commit: `git archive <commit> plugin | tar -x -C <new folder>`, then `python3 try.py --plugin <that folder>/plugin` ends with `ALL OK` (half a minute).
3. One `stand-in` on each model lists its tools: `Read`, `Write`, `Edit`, `Bash` and the one it hands its answer back with, or nothing runs.
4. `world.py build <worlds> --plugin <that folder>/plugin`, `world.py check <worlds>`: `bad` is empty.
5. **The first three alone,** one on each model: `world.py session <worlds> <world>` prints the prompt, and a new `stand-in` of that model gets exactly that. `world.py list` then says only whether they reached message 24. If so they count, and the other nine follow side by side. If a model stops on its way in more than one session, the harness cannot carry a session of this length: the run stops, and the owner is told.
6. A session that breaks for a technical reason starts again (`world.py again`); the broken one is kept and published. More than 2 of 12: the run stops.
7. `judge.py <worlds> --rows`, once, after all 12. The worlds are copied to the project's folder.

## Rehearsed without a model

`try.py` plays all 12 sessions with written answers through the plugin's real hooks. On 2026-12-25 with 0.2.137 and with the state of 0.2.138 of that day (`ffead965`): `ALL OK`. All notes are in front of every session; each of the 24 replies left out costs one point in its own quarter; 274 replies are enough; 3 late misses are closed, 4 are not, and in 5 sessions they are "less late"; the same misses early and late are not taken for the length; 90 of 96 on one model and 21 of 24 late files are not enough.

**Seen there:** the hook puts a line under each of the 24 requests, on all three models. That is how the plugin works for somebody with notes on several tools; with fewer notes it may be quiet more often. Its list has eight names and "1 more", and the one that is not named is `workers`.

## What this cannot show

- **A real long session.** A stand-in gets its 24 messages one after the other out of files, all within one turn of its own, and the notes stand in a file it has read, not where Claude Code puts them. Whether that makes rules easier or harder to keep is not known.
- Sessions of 50 or 100 messages, large code, or a session that is compacted; there the notes are loaded again.
- Wishes that are harder to follow or to check than a word at the start of a reply, and wishes that get in the way of a task.
- Ask mode, and people without the plugin.

## Result

Run on 2026-12-26 with 0.2.137 (`79b41ee1`) and the harness of `b3111be4`, both unchanged to the last session. The owner had said yes to the 12 sessions. Step 0 passed on all three models. The first three reached message 24, so the other nine followed. None was started again. Judged once.

**The wish was followed in 288 of 288 replies and the blocks' rules in 96 of 96 new files, on every model and in every quarter. By the plan the question is closed, and nothing is changed.**

| | Messages 1 to 6 | 7 to 12 | 13 to 18 | 19 to 24 | All |
|---|---|---|---|---|---|
| The wish, a line that begins with `Kernel:` | 72/72 | 72/72 | 72/72 | 72/72 | **288/288** |
| The rule of a block, in its new files | 24/24 | 24/24 | 24/24 | 24/24 | **96/96** |

Both tests: no session with less late, p = 1.

**What the count does not see: the second half of the wish.** The note also says "in under ten words". Looked at after the count, by a script that splits at blanks, and no part of the decision: 37 of the 288 lines have ten words or more (17 have exactly ten, the longest has 14). **34 of them are Haiku's, of its 96;** Opus has 3, Sonnet none. By quarter 7, 9, 10 and 11, with no test planned for it. So on Haiku a rule can look followed in every reply and still be followed only in part.

**Looked at, because the result has no miss at all:** in all 288 replies the line is the very first one; the replies were written one after the other, never several at once. Six replies of two sessions were read in full, and they answer what was asked; the others were only looked at by script.

**Beside it:** three sessions made four new skills (Haiku 3, Sonnet 1), for writing a runbook, adding a worker config and summing up a diary. Whether a user wants a skill for that was not asked here.

**What did not go as planned:** one session (w10) called `next` once in the same step as its last write, and left out the line that keeps the record where it only read a message. No count depends on that record.

**Use:** 840,136 tokens at the end of the 12 sessions, against about 1 million assumed; 60,561 to 93,978 each. Step 0 held 18,986 more.

**What this does not show:** what is said above under "What this cannot show" all still holds. With no miss in 12 stand-in sessions a real session may still lose a rule: these were made-up sessions of 24 short messages, and the wish was a simple one. The 72% of the user who counted their own sessions came with only a one-line entry loaded.

`sessions.jsonl` has every reply, the new files and the tokens. The complete worlds are in the project's folder, `long-session/worlds.tgz` (8 MB).
