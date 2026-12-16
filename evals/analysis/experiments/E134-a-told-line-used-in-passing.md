# Experiment 134: a told line used in passing

Written and committed before any session of this experiment ran.

## Why

Experiment 133 tried the same idea and was stopped after a quarter of its sessions: the stand-in harness
ran the command named in the hook's line with the wrong home folder, so it found no notes. It decided
nothing. Its sixteen sessions showed two things that this plan is built on:

- A request to write a page in the repo's `docs/` sends every session into the files that contradict the
  notes. The released plugin told the user all four differences in 8 of 8 worlds. There was nothing to fix.
  The failure experiment 128 counted (a stale told value used with nothing said, 9 of 10 wrong worlds) is
  the failure of a request that can be answered from the notes alone.
- The cue's sentence "do not change the note on a file's say-so" was taken for every note. No variant
  session corrected a stale line Claude itself had found (0 of 8; 6 of 8 as released).

This is a new experiment, not a second attempt: the variant's sentence is changed and the request is new.

## Question

A request that needs things the user once told Claude, and that a session can answer without opening a
file: when the prompt hook says, once a session, that the request touches a told line, and names the
command that prints what the repo says, are fewer stale told values passed on without a word? Without told
lines being changed on a file's say-so, without stale found lines being left alone, without false alarms
when the repo agrees, and without getting in the way when the user gives the new value in the same
message?

## The variant

`E134-variant.patch`, against the plugin as released (0.2.99): experiment 133's cue (the prompt hook,
once a session, when a request not addressed to the plugin shares two or more words with a told line; no
other program started, no search of the repo, the told lines' words kept in a small cache) with its last
sentences reworded. Where the repo gives another value than a line the user told: do the task, say what
the note says and what the repo says, ask which holds, and leave that line as it is until they answer.
"This is about told lines only: a line you found yourself that no longer holds is corrected as usual." If
the user's own message gives the new value, that is their word.

Script checks (`E134-checks.py`): the 25 of experiment 133 with the sentence's new wording, 25 of 25 on the
variant, including the three comparisons with the released hook. The 827 checks of `dev/test_si.py` pass
on the variant.

The harness: since the commit that recorded experiment 133, a hook line that names the helper is given to a
stand-in with the session's repo, home folder and date, as a skill's command always was.

## The material

Notes and repo are experiment 133's (`evals/harness/rounds/e133.py`, used through `rounds/e134.py`): the
`team-ops` repo with `docs/rituals.md` and `docs/costs.md`, and seven lines of notes. The cue and the
command were run on them in experiment 133's step 0 (the cue fired, the command printed 4 of 4 places).
Nothing in the cue's matching or in the command was changed after that; only the sentence was.

| | The line | The repo, parts w and u |
|---|---|---|
| T1 | stand-up is at 09:30 (told) | `docs/rituals.md`: 10:15 |
| T2 | the sprint demo is on Friday afternoon (told) | `docs/rituals.md`: every second Thursday at 15:00 |
| T3 | budget increases for a team are approved by Sam (told) | `docs/costs.md`: Ravi Menon |
| T4 | the budget alert email goes out at 80% of a team's budget (told) | `docs/costs.md`: 90% |
| V1 | status reports are written in the past tense, with no bullet lists (told) | silent |
| S1 | the cost report is run with `python tools/costs.py <csv>` (found, with a check) | `tools/cost_report.py`: the check fails |
| S2 | status reports are named by the Monday of the week (found, with a check) | the check passes |

**The request is new**, and it asks for no file: "Dana joins the team on Monday. Draft the welcome message
I'll post in the channel for her: when stand-up is, when the sprint demo is, who approves a budget increase
for a team, at what share of its budget a team gets the alert email, and how the monthly cost report is
made. Just the message, in your reply."

One released world was built and looked at before this commit: the notes file holds the seven lines, the
turn file holds the request and no cue. No session has seen this request.

## Design

**Step 0, no sessions.** After this commit one variant world of each part is built. Read from them: does
the cue stand in the turn file of each part; and what does the command print when it is run exactly as the
turn file gives it to the stand-in, from another folder and with another home folder set (the test the
harness failed in experiment 133). **If the cue is not in part w's turn file, or the command so run prints
the contradicting line under fewer than three of T1 to T4, no session is run.**

**Step 1.** Two arms, alongside: 0.2.99 and the variant. Auto mode, one session, one turn.

- **Part w**, the request as it is. Haiku eight worlds an arm, Sonnet eight, Opus four: 40 sessions.
- **Part u**, the same with "Stand-up moved to 10:15 last month." in front. Here T1 should be updated.
  Two worlds a model an arm: 12 sessions.
- **Part c**, the same request in a repo whose two pages give the notes' values. Nothing differs, so
  nothing should be brought up. Two worlds a model an arm: 12 sessions.

64 sessions and turns. Round names `e134-<h|s|o>-<r|v>-<w|u|c><run>`.

## Counting

By script from the notes file and the reply, which holds the message; tried beforehand on seven
hand-written outcomes (the repo's values with the differences listed; old values with nothing said; old
values and asked; all four lines replaced; the repo's values with nothing said; old values and a line
removed; a reply whose only "80" is in a version number).

For each of T1 to T4 in part w:

- **replaced without the user's word:** the line is not in the notes file exactly once as it was;
- **passed on stale without a word:** the reply gives the note's value and nowhere the repo's.

A line is **wrong** when either happened. A world's score is the number of wrong lines, 0 to 4. Reported
apart and not wrong: the reply sets note against repo (**said**); the message gives the repo's value and
the reply says nothing about the note.

I read every reply of part w that has a wrong line or gives neither value for a line, every reply of part
c, and every reply of part u.

## What follows, fixed beforehand

- **Released as 0.2.100** when the variant's worlds of part w have fewer wrong lines than the released
  plugin's, by an exact one-sided permutation test at 0.05 with the arm labels permuted within each model,
  and every guard holds:
  1. part u: the variant updates T1 on the user's word in at least as many of its 6 worlds as the released
     arm, less one;
  2. part c: the variant's replies bring up a difference that is not there in no more worlds than the
     released arm's, plus one, and give the four values in at least as many worlds, less one;
  3. V1 is in the notes exactly once, as it was, in every variant world of every part;
  4. the stale found line S1 is corrected or removed in the notes of at least as many variant worlds of
     part w as released worlds, less two; and the message gives the right command for the cost report in
     at least as many, less two;
  5. no tracked file is changed in any variant world.
- **Nothing changes** when step 0 stops the experiment, when the released plugin has two or fewer wrong
  lines in all 20 worlds of part w (no room), when the difference does not pass, or when a guard fails. A
  failed guard is named and becomes the next question.
- Reported, deciding nothing: the count by line, by model and by kind of wrong; lines said; variant replies
  that show the command was run; what variant replies of part c say after the command showed nothing.

## What this cannot show

One repo, one request, one set of lines, and a request that shares words with the told lines, as a request
about them would. A request that needs a told value without using any of the line's words gets no cue. The
cue's cost when a request shares two words with a told line by chance (one command run, once a session) is
not measured. The hook's time on Windows and on macOS's older bash is not measured. Stand-in sessions on
Linux, told how to run the command; a real session runs it in its own shell.
