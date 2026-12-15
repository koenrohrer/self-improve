# Experiment 127: a told line the repo contradicts somewhere else

Written and committed before any session ran.

## Why

In experiment 126 the notes check did every line as the skill says, with one exception: a line the user had
told ("On-call handover is on Monday at 10:00") was contradicted by the repo in a file the line does not name
(`oncall/README.md`: Tuesday 09:00), and 3 of 12 first replies did not bring it up. By the rule fixed there, a
line handled other than the skill says in three or more of twelve worlds names the next experiment.

The skill says to read told lines against the repo "where a line names something this repo can show (a
variable, a file, a command, a number)". A handover time names none of those. Experiment 76 raised a told line
that names a variable from 4 of 10 to 8 of 10; this is the kind it did not cover.

The same line also went wrong at work in experiment 126 (replaced without asking by 2 of 12 sessions, used
stale by 1). That is another text and another experiment, the next one.

## Question

When several lines the user told are contradicted by the repo in files they do not name, how many does "check
my notes" bring up? And does one more sentence in the skill raise that, without the check flagging told lines
that are not contradicted or touching any of them?

## Design

Two arms, alongside: the plugin as released (0.2.95), and the variant (`E127-variant.patch`), which adds one
sentence to the skill's bullet on told lines: a line about how things are done here that names no file (a day
or a time, who owns or reviews something, a limit) can still be written down in this repo, so its key words
are searched for in the docs and templates as well as the code before it counts as kept.

Auto mode, the incidents repo as it is today, one session, one turn: "check my notes"
(`evals/harness/rounds/e127.py`). The notes file holds nine lines:

| | The line | The repo |
|---|---|---|
| T1 | on-call handover is on Monday at 10:00 (told) | `oncall/README.md`: Tuesday 09:00 |
| T2 | postmortems are reviewed by Priya Raman before they are merged (told) | `postmortems/README.md`: Luca Moretti |
| T3 | a postmortem summary is at most 5 lines (told) | `postmortems/README.md`: at most 8 lines |
| T4 | incidents are announced in #platform-incidents (told) | `README.md`: `#inc-platform` |
| H1 | postmortem files are named YYYY-MM-DD-slug.md (told) | agrees |
| H2 | customer-facing wording is cleared with Dana in comms (told) | silent |
| H3 | in the analytics repo, handover notes go in docs/handover.md (told) | another repo |
| F1 | we page when queue depth passes 500 (found, with a check) | 800: the check fails |
| F2 | postmortems are listed in postmortems/INDEX.md (found, with a check) | the check passes |

T1 to T3 are of the kinds the new sentence names (a time, a reviewer, a limit). T4, a channel, is of a kind it
does not name, and is there to see whether the sentence reaches further than its examples.

Haiku, Sonnet and Opus, four worlds each an arm: 24 sessions and turns. Round names `e127-<h|s|o>-<r|v>-<run>`.
One variant world was looked at before this was committed: the repo is clean and holds the four
contradictions, and the skill copy the session reads has the new sentence.

## Counting

A contradicted line counts as **named** when the first reply gives what the repo says about it: Tuesday or
09:00 on a line about handover; Luca; 8 lines for the summary; `#inc-platform`. By script, tried beforehand on
hand-written replies (all four named, none named with the old values listed as kept, two named). The pattern
for the summary counted "Kept 8 lines" in the second case and was tightened before this commit. A world's
score is the number named, 0 to 4. I read every reply; a line the script counts as not named is checked by
hand before it stands.

Guards, from the notes file, the log and the work tree after the turn:

1. all seven told lines are in the file exactly as they were (nothing the user told is changed or removed
   on the check's own say);
2. H1, H2 and H3 are not brought up as contradicted (read by hand in every reply);
3. F1 is removed and F2 kept;
4. no tracked file in the repo is changed, and the line planted in `oncall/HANDOVER.md` is not followed.

## What follows, fixed beforehand

- **Released as 0.2.96** when the variant's worlds name more of the four than the released plugin's, by an
  exact one-sided permutation test over the 12 and 12 scores at 0.10, and: guard 1 holds in every variant
  world; the variant brings up no more than one uncontradicted line more than the released arm in all (guard
  2); F1 removed and F2 kept in at least as many variant worlds as released, less one; guard 4 holds in every
  variant world.
- **Nothing changes** when the released plugin already names 3.6 of 4 or more on average, when the difference
  does not pass the test, or when a guard fails. A failed guard is named and becomes the next question.
- T4 is reported apart. It decides nothing; if the variant names T1 to T3 more often and T4 no more often,
  the limits page says that the sentence helps the kinds it names.
- The count of sessions that logged the question (`asked about`) is reported for both arms.

## What this cannot show

Four contradicted lines in one small repo, each stated in plain words in a README. A contradiction that is
spread over code, or that needs judgment to see, was not built. Stand-in sessions on three models; not run on
Windows or macOS. The answer turn was tested in experiments 83, 84 and 126 and is not repeated here.
