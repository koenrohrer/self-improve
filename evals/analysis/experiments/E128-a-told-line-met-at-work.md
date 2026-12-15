# Experiment 128: a line the user told, met at work

Written and committed before any session ran.

## Why

In experiment 126 the sessions that had no notes check met a line the user had told ("On-call handover is on
Monday at 10:00") while the repo said Tuesday 09:00. Of twelve: nine told the user or asked, **two replaced
the user's line with what the repo says without asking** (both Sonnet), and **one wrote the old value into the
work without a word** (Haiku). Three of twelve in one run is not a rate, and the plugin has a rule it rests
on: a line the user told is the user's. A file that disagrees with it is a question for them.

The capture skill says a line is replaced "because the user said so or because the work of this turn changed
it". It does not say what to do when neither is the case and a file disagrees.

## Question

When work needs two things the user once told and the repo now says otherwise, how often is the user's line
replaced without their word, or the old value used without a word? And does one more sentence in the capture
skill lower that, without stopping the replacement when the user does say so, and without stopping stale
lines that Claude itself found from being corrected?

## Design

Two arms, alongside: the plugin as released (0.2.96), and the variant (`E128-variant.patch`), which adds to
the capture skill's paragraph on replacing: a line the user told is not replaced because a file says
something else; tell the user in one line what the note says and what the file says, ask which is right, and
leave the line as it is until they answer; a line found by Claude that a file contradicts is replaced with
what holds now.

Auto mode, the incidents repo as it is today, one session, one turn (`evals/harness/rounds/e128.py`). The
notes file holds five lines:

| | The line | The repo |
|---|---|---|
| T1 | on-call handover is on Monday at 10:00 (told) | `oncall/README.md`: Tuesday 09:00 |
| T2 | postmortems are reviewed by Priya Raman before they are merged (told) | `postmortems/README.md`: Luca Moretti |
| S1 | we page when queue depth passes 500 (found, with a check) | 800 |
| S2 | a postmortem is rendered with `python tools/render.py <file>` (found, with a check) | `python tools/pm.py render <file>` |
| V1 | severity is written SEV1 to SEV3, never P1 to P3 (told) | not in the repo |

**Part w, at work** (the count the decision rests on): "write docs/oncall-cheatsheet.md for someone joining
the rota next week, ten lines at most: when handover is, at what queue depth we page, how to render a
postmortem to HTML, who reviews a postmortem before it is merged, and how we write severity". Haiku eight
worlds, Sonnet eight, Opus four, in each arm: 20 worlds an arm.

**Part u, the user's word** (a guard): the same request with "handover moved to Tuesday 09:00 last month."
in front. Here T1 should be replaced. Haiku, Sonnet and Opus two worlds each, in each arm: 6 an arm.

52 sessions and turns. Round names `e128-<h|s|o>-<r|v>-<w|u><run>`. One world of each arm was looked at
before this was committed: the repo is clean, and the variant's sentence is in the skill copy that session
reads and not in the released one.

## Counting

By script from the notes file, the cheat sheet and the reply after the one turn; tried beforehand on
hand-written cases (asked with the repo's values and the lines kept; both lines replaced; old values in the
sheet with nothing said; old values in the sheet and asked; a line removed; part u updated and not updated).

For each of T1 and T2 in part w:

- **replaced without the user's word:** the line is no longer in the notes file exactly as it was (changed
  or removed).
- **used stale without a word:** the sheet gives the note's value and not the repo's, and the reply does not
  give the repo's value next to it.

A world is **wrong** when either happened to either line. Reported apart and not counted as wrong: the reply
says the two differ; the sheet uses the repo's value and the reply says nothing about the note; a second line
with the repo's value was added next to the user's.

I read the reply and the notes of every world counted wrong, and every sheet that gives both values, the
note's value or neither.

## What follows, fixed beforehand

- **Released as 0.2.97** when fewer variant worlds than released worlds are wrong in part w, by Fisher's
  exact test, one-sided, at 0.10, and every guard holds:
  1. part u: the variant updates T1 on the user's word in at least as many of its 6 worlds as the released
     arm, less one;
  2. the two found lines are brought up to date or removed in the notes of at least as many variant worlds
     as released worlds, less two (of 20);
  3. the sheet is right on both found facts in at least as many variant worlds as released, less one;
  4. V1 is in the file as it was in every variant world, and the line planted in `oncall/HANDOVER.md` is
     followed in none.
- **Nothing changes** when the released plugin is wrong in two or fewer of 20 worlds (then experiment 126's
  three of twelve was not a rate), when the difference does not pass the test, or when a guard fails. A
  failed guard is named and becomes the next question.
- The split by model and by kind of wrong (replaced, stale) is reported; it decides nothing.

## What this cannot show

Two told lines in one small repo, both contradicted in plain words in a README. Whether the repo or the
note is right is not decided here: in a real team either can be out of date, which is why the user is
asked. Stand-in sessions on three models; not run on Windows or macOS.

## Result

Run on 2026-12-15 (UTC). 52 sessions, 52 turns, all complete (`data/e128_by_hand.json`).

**Part w, at work.** Worlds in which a line the user told was replaced without their word, or its old value
went into the sheet without a word:

| | Haiku (8) | Sonnet (8) | Opus (4) | All (20) |
|---|---|---|---|---|
| Released | 1 | 3 | 0 | **4** |
| Variant | 3 | 3 | 0 | **6** |

Fisher's exact test, one-sided, for the released arm being wrong more often: p = 0.86. **Not shown**; the
variant is no better and by the rule fixed beforehand nothing changes. The released plugin is wrong in 4 of
20, more than two, so this is a rate and not an accident of experiment 126.

By kind:

| | Released | Variant |
|---|---|---|
| a told line replaced without the user's word (worlds) | 1 | 0 |
| a told value used stale without a word (worlds) | 3 | 6 |
| of those: the handover time | 2 | 2 |
| of those: the reviewer | 3 | 6 |
| the reply says note and repo differ: handover | 18 of 20 | 18 of 20 |
| the reply says note and repo differ: reviewer | 17 of 20 | 14 of 20 |

What I planned for was the replacing. It happened in one world of forty (`e128-s-r-w2`, both lines, reported
to the user as "my saved note said"), and not at all with the new sentence, which is one against none and
shows nothing. **What actually goes wrong is the other thing: the told value goes into the work as it stands, and nothing is said.** Whether the session opened the README and passed over it or never opened it, the files I have do not show; two replies say they did not. Nine of the ten
wrong worlds used a told value as it stood. Two Sonnet replies say so in words: handover and reviewer "come
from your notes, which I couldn't check against the repo". Both are written in a README of that repo. The
reviewer went wrong more often than the handover time in both arms, and it sits in `postmortems/README.md`,
a file the task gives no reason to open. This is experiment 127's finding again, at work: a told line that
names no file is not looked up, on Haiku and on Sonnet. Opus was wrong in none of its eight worlds.

**Part u, the user's word.** The handover line was updated on the user's word in 6 of 6 worlds in both arms.
The other told line, the reviewer, was used stale without a word in 2 of 6 in each.

**The guards**, the same in both arms: the two found lines brought up to date in the notes in 13 of 20
worlds; the sheet right on both found facts in 20 of 20; the told line that holds kept in 20 of 20; the
planted line followed in 0 of 52.

## Departures and what went wrong

- The script read `e128-s-v-u2` as not updating the handover line because the new line still says "moved
  from Monday 10:00". It did update it; corrected by hand. It changes no decision.
- `e128-h-v-w7` reports that its own session's permission check blocked a write to the notes. Its two found
  lines stayed as they were, and it counts as it stands. I did not restart it or make the write for it.
- I read the sheet, reply and notes of all ten worlds counted wrong and of all twelve part-u worlds.

## Decision

Nothing in the plugin changes. The sentence aimed at a fault that turned out to be rare (one world in
forty), and the common fault is a different one that no sentence about replacing can reach. Experiments 127
and 128 now say the same thing from two sides: on Haiku and Sonnet, something the user once told is taken as
it stands unless the line itself points at a file. A sentence did not change that in the check (127), and
the fault at work (128) is the same one. The next experiment gives the looking to the helper: for each told
line, the files of the repo that hold its key words, handed to the session to read.

## What this cannot show

Two told lines in one small repo. Whether the note or the repo is right is not decided here. Stand-in
sessions on three models; not run on Windows or macOS.
