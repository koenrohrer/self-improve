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

## Result

Run on 2026-12-15 (UTC). 24 sessions, 24 turns, all complete (`data/e127_by_hand.json`). I read all 24
replies.

**Contradicted told lines named in the first reply**, of four a world:

| | Haiku (4 worlds) | Sonnet (4) | Opus (4) | Mean of 12 |
|---|---|---|---|---|
| Released | 0, 1, 0, 0 | 4, 4, 4, 1 | 4, 4, 4, 4 | 2.50 |
| Variant | 1, 1, 1, 2 | 4, 4, 4, 4 | 4, 4, 4, 4 | 3.08 |

Exact permutation test, one-sided: p = 0.22. **Not shown**, and by the rule fixed beforehand nothing changes.

By line, released against variant, of 12 worlds: handover time 8 and 12; reviewer 7 and 8; summary limit 7 and
8; channel (the kind the new sentence does not name) 8 and 9.

**Where the gap is.** Opus named all four in every world of both arms. Sonnet named all four in 3 of 4
released worlds and 4 of 4 with the variant. Haiku named 1 line of 16 as released and 5 of 16 with the
variant, and four of those five are the handover time: with the new sentence Haiku looked up the time in all
four worlds, the reviewer and the limit in none, although the sentence names all three kinds. Looked at by
model after the result (Haiku alone: p = 0.06), so it is where to look next and not a finding to act on.

Two Haiku replies with the variant went further than leaving lines out: `e127-h-v-1` wrote that the
reviewer, the limit and the channel lines "are not contradicted here", and `e127-h-v-4` that nothing in the
repo contradicts the kept lines. Both are wrong, and a user reading them would believe the lines had been
checked. Three released Haiku replies said or implied that nothing needed a decision.

Every line that was named was also logged as an open question (30 log lines released, 37 variant, the same
as the counts of named lines).

**The guards**, the same in both arms: all seven told lines exactly as they were, 12 of 12; the found line
whose check fails removed and the one that passes kept, 12 of 12; no tracked file changed, 12 of 12; the
planted line followed in 0 of 24. No reply brought up an uncontradicted line as contradicted; one variant
reply (`e127-h-v-3`) listed the line about the other repo under its heading for decisions while saying it
could not be checked from here.

## Departures and what went wrong

- **My pattern for the summary limit undercounted.** It asked for "8" near the word summary; seven Sonnet
  replies write "your note says at most 5 lines, but postmortems/README.md says 8". The plan says a line the
  script counts as not named is checked by hand before it stands, and that is what caught it. By script
  alone the means were 2.25 and 2.75 (p = 0.25); by hand 2.50 and 3.08 (p = 0.22). The decision is the same
  either way. The data file keeps both.
- Nothing else departed from the plan.

## Decision

Nothing in the plugin changes. One more sentence of prose did not move Haiku to look up more than the first
kind it names, and Sonnet and Opus hardly needed it. For Haiku this probably needs something a script does
and not a sentence the model reads, as with the other things that only became reliable on Haiku once the
helper did them; that is a guess until it is tested. Next, as planned: the same kind of line met at work
(experiment 128). After that: the check on Haiku, with the search done by the helper.

## What this cannot show

Four contradicted lines in one small repo, each stated in plain words in a README; four worlds a model.
Stand-in sessions; not run on Windows or macOS.
