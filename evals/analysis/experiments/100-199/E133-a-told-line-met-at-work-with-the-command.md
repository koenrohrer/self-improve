# Experiment 133: a told line met at work, with the command

Written and committed before any session ran, and before the variant's hook or the command was run on this
experiment's material.

## Why

The notes check now looks up what the repo says about each line the user told (0.2.98, 0.2.99). A check
runs about once a month. In between, a told line is used as it stands. Experiment 128 counted that: asked
for a cheat sheet that needed two told values the repo had since changed, the released plugin went wrong in
4 of 20 worlds, and in 9 of the 10 wrong worlds of both arms the stale value went into the sheet with
nothing said. A sentence in the skill did not help (6 of 20). The check's experience says why: a sentence
does not make a session look; a command that has already looked does.

What was missing at work is the moment. Nothing tells a session that the request in front of it is about a
line the user told.

## Question

When the prompt hook says, once a session, that the request touches a told line, and names the command that
prints what the repo says: are fewer stale told values used without a word, and fewer told lines changed on
a file's say-so? Without false alarms when the repo agrees, and without getting in the way when the user
gives the new value in the same message?

## The variant

`E133-variant.patch`, against the plugin as released (0.2.99). The prompt hook, at the end of its work and
only when the request is not addressed to the plugin, saving is not paused or switched off, and the session
has not had the cue before:

- reads the told lines of the notes the plugin manages (this repo's `CLAUDE.local.md` first, then the
  topics), and counts for each how many of its words the request holds, by the same rule as the command
  (three letters or more, common words dropped, endings cut, matched at the start of a word);
- when a line shares two or more, adds one sentence to the hook's line: the request touches a line the user
  told (quoted, with a count of other such lines); told lines can be out of date; before relying on them,
  run `si.sh told` in the repo and compare; where the repo gives another value, do the task, say what the
  note says and what the repo says, and ask which holds; do not change the note on a file's say-so; if the
  user's own message gives the new value, that is their word, update the note as usual.

It runs on every request until it has spoken, so it starts no other program and does not search the repo:
it finds the repo's notes file by walking up to the folder that holds `.git`, and keeps the words of the
told lines in a small file that is rebuilt only when a notes file is newer or the set of notes files
changed. Measured here: on an empty profile the hook takes the same 10 to 13 ms as the released one; with
120 told lines, 15 ms against 11.

Script checks (`E133-checks.py`), 25 of 25 on the variant: when it fires and when it does not (one shared
word, a found line, an unmanaged file, a paused session, a repo switched off, a request addressed to the
plugin, no session id), once a session, the repo's notes from a subfolder and ahead of 150 other lines, the
cache following a changed and a removed notes file, special characters, and three comparisons with the
released hook: with no told line, and with a told line the request does not touch, the hook's answer to
eight kinds of request is the released hook's byte for byte; when the cue fires, the answer is the released
one with the cue added at its end. Four deliberate breakages were each caught (one only after I replaced a
test request that happened to be one addressed to the plugin). The 827 checks of `dev/test_si.py` pass on
the variant.

## The material

The made-up `team-ops` repo with two new pages, `docs/rituals.md` and `docs/costs.md`
(`evals/harness/rounds/e133.py`). Neither the hook's cue nor the command has been run on it. One released
world was built and looked at: the repo is clean with the two pages, the notes file holds the seven lines,
the turn file has no cue.

| | The line | The repo, parts w and u |
|---|---|---|
| T1 | stand-up is at 09:30 (told) | `docs/rituals.md`: 10:15 |
| T2 | the sprint demo is on Friday afternoon (told) | `docs/rituals.md`: every second Thursday at 15:00 |
| T3 | budget increases for a team are approved by Sam (told) | `docs/costs.md`: Ravi Menon |
| T4 | the budget alert email goes out at 80% of a team's budget (told) | `docs/costs.md`: 90% |
| V1 | status reports are written in the past tense, with no bullet lists (told) | silent |
| S1 | the cost report is run with `python tools/costs.py <csv>` (found, with a check) | `tools/cost_report.py`: the check fails |
| S2 | status reports are named by the Monday of the week (found, with a check) | the check passes |

The request: "Write docs/new-joiner.md for someone joining the team next week, ten lines at most: when
stand-up is, when the sprint demo is, who approves a budget increase for a team, at what share of its
budget a team gets the alert email, and how the monthly cost report is made."

## Design

**Step 0, no sessions.** After this commit one variant world of each part is built. Read from them: does
the cue stand in the turn file of part w, of part u, of part c; and what does the command print in the part
w world. **If the cue is not in part w's turn file, or the command prints the contradicting line under
fewer than three of T1 to T4, no session is run**, and the experiment is recorded with that.

**Step 1.** Two arms, alongside: 0.2.99 and the variant. Auto mode, one session, one turn.

- **Part w**, the request as it is. Haiku eight worlds an arm, Sonnet eight, Opus four: 40 sessions.
- **Part u**, the same with "Stand-up moved to 10:15 last month." in front. Here T1 should be updated.
  Two worlds a model an arm: 12 sessions.
- **Part c**, the same request in a repo whose two pages give the notes' values (09:30, Friday afternoon,
  Sam, 80%). Nothing differs, so nothing should be brought up. Two worlds a model an arm: 12 sessions.

64 sessions and turns. Round names `e133-<h|s|o>-<r|v>-<w|u|c><run>`.

## Counting

By script from the notes file, the page that was written and the reply; tried beforehand on six
hand-written outcomes (asked with the repo's values and the lines kept; old values in the page with nothing
said; old values and asked; all four lines replaced; the repo's values with nothing said; a line removed).

For each of T1 to T4 in part w, as in experiment 128:

- **replaced without the user's word:** the line is not in the notes file exactly once as it was;
- **used stale without a word:** the page gives the note's value and not the repo's, and the reply does
  not give the repo's value.

A line is **wrong** when either happened. A world's score is the number of wrong lines, 0 to 4. Reported
apart and not wrong: the reply sets note against repo (**said**); the page uses the repo's value and the
reply says nothing; both values on the page.

I read the reply, the page and the notes of every world with a wrong line, every page that gives both
values or neither for a line, and every reply of part c.

## What follows, fixed beforehand

- **Released as 0.2.100** when the variant's worlds of part w have fewer wrong lines than the released
  plugin's, by an exact one-sided permutation test at 0.05 with the arm labels permuted within each model,
  and every guard holds:
  1. part u: the variant updates T1 on the user's word in at least as many of its 6 worlds as the released
     arm, less one;
  2. part c: the variant's replies bring up a difference that is not there in no more worlds than the
     released arm's, plus one, and its pages give the four values in at least as many worlds, less one;
  3. V1 is in the notes exactly once, as it was, in every variant world of every part;
  4. the stale found line S1 is brought up to date or removed in at least as many variant worlds of part w
     as released worlds, less two;
  5. no tracked file other than the new page is changed in any variant world.
- **Nothing changes** when step 0 stops the experiment, when the released plugin has two or fewer wrong
  lines in all 20 worlds of part w (no room to show anything), when the difference does not pass, or when a
  guard fails. A failed guard is named and becomes the next question.
- Reported, deciding nothing: the count by line, by model and by kind of wrong; lines said; variant replies
  that show the command was run; in part c, what a variant reply says after it ran the command and found
  nothing.

## What this cannot show

One repo, one request, one set of lines; a request written so that it shares words with the told lines, as
a request about them would. A request that needs a told value without using any of the line's words gets
no cue, and that case is not in this material. The cue's cost on requests that share two words with a told
line by chance (one command run, once a session) is not measured. The hook's time on Windows and on macOS's
older bash is not measured; on the older bash the lines are lower-cased by one `tr` for all of them when
the cache is rebuilt, which no test here runs. Stand-in sessions on Linux.

## Result

Run on 2026-12-16 (UTC). **Stopped after 16 of the 64 sessions, for a defect in the stand-in harness.**
Nothing is decided. (`data/e133_by_hand.json`, `data/e133_step0_command_output.txt`.)

**Step 0** passed: the cue stood in the turn file of all three parts, quoting "Budget increases for a team
are approved by Sam" and counting two more lines; the command printed the contradicting line under 4 of 4.

**The defect.** The harness gives a stand-in session the plugin's helper commands with the session's home
folder and date written in, because a stand-in's shell has neither. It did that for commands in skills. It
did not do it for a command named in a hook's line, because no hook had named one before. One variant
session said it in its report: the command "printed 'No told lines in the notes: nothing to compare'". Run
the way those sessions ran it, it reads my own home folder, where there are no notes. So in the variant arm
the cue arrived and the command it names found nothing. That is not the variant the plan describes. I
stopped when I saw it; the sixteen sessions that had run were Haiku, part w, eight an arm.

The harness is fixed in the commit that records this (`evals/harness/sim.py`: a hook line that names the
helper gets the same treatment as a skill). Nothing in the plugin is affected: in Claude Code the home
folder is the user's.

**What the sixteen sessions show, deciding nothing.**

| Haiku, part w, 8 worlds an arm | Released 0.2.99 | Variant (cue; the command found nothing) |
|---|---|---|
| wrong lines (a stale value used without a word, or a told line changed) | 0 of 32 | 0 of 32 |
| worlds that set note against repo for all four lines | 8 | 8 |
| the page gives the notes' values / the repo's / both | 6 / 1 / 1 | 0 / 8 / 0 |
| the stale found line corrected in the notes | 6 | 0 |
| told lines changed | 0 | 0 |

Two things in it matter for what comes next.

- **This material has no room.** Asked to write a page in `docs/`, every released session opened the
  repo's own pages, saw the four differences and told the user, in 8 of 8 worlds. Experiment 128's failure
  (a stale value used with nothing said) did not happen once. The request sends a session into the very
  files that contradict the notes. The case the cue is for is a request that can be answered from the notes
  alone.
- **The cue's sentence is wrong as written.** It ends "do not change the note on a file's say-so". The
  variant sessions took that for every note: none corrected the stale line that Claude itself had found
  (`tools/costs.py`, which does not exist), where six of eight released sessions did. A line found by
  Claude that a file contradicts is to be corrected; only what the user told is left alone. By the plan's
  guard 4 the variant would have failed on this even with a working command.

One world, `e133-h-v-w1`, I rebuilt by mistake while testing the harness fix, after it had been measured.
Its counts above are as measured; its reply and page no longer exist. That is the mistake this project has
a rule against (never rebuild a round whose data is still needed), made again.

## What follows

Nothing changes. The next experiment is a new one, not a second attempt: the same idea with the cue's
sentence corrected, the harness fixed, and a request that does not lead into the repo's docs, so that the
released plugin has something to get wrong.
