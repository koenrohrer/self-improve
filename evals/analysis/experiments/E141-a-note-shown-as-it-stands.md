# Experiment 141: a note shown as it stands

Written and committed before any counted session ran.

## Why

Experiment 140 counted `/self-improve:notes-show` for the first time. It lists everything and changes
nothing, and one condition failed: asked about one topic, a line was shown as it stands in its file in 6
of 10 replies. Reading showed the larger form of the same thing. In 7 of 10 full views no line says "told
by user", and in 5 of them no line says where it came from at all; Sonnet and Opus reword the bracket
("told by you", "found by me") or cut it. Two topic views also gave a cap of 30 where the settings say 20,
because the skill tells that short answer to skip the settings.

Who a line came from is what the plugin acts on: a told line is asked about before it is changed, a found
line is corrected at once. The view that shows the user their notes should show which is which.

## Question

Does one paragraph in the skill make notes-show show every note line as it stands in its file, without
losing anything else the view shows?

## The variant

`E141-variant.patch` (applies to `plugin/`): two changes to `skills/notes-show/SKILL.md`.

- After the first line: "Wherever you show a note, show the line as it stands in its file, bracket
  included: `(2026-12, told by user)` or `(2026-12, found by Claude, check: ...)`. The bracket is how the
  user sees which lines are their own word and which ones you worked out, so do not shorten it, drop it or
  reword it ("told by you")."
- In the paragraph for one topic, "Skip steps 3 to 6 and the settings." goes on: "and give each file's
  number of lines without a cap: the cap is in the settings file, which this short answer does not read."

Nothing else in the plugin differs. No hook changes.

## Design

Experiment 140's profile and two of its requests (`evals/harness/rounds/e141.py`), the released plugin
(0.2.101) beside the variant, on fresh worlds.

| Kind | The request | Sessions an arm (Haiku, Sonnet, Opus) |
|---|---|---|
| f, the full view | `/self-improve:notes-show` | 4, 4, 2 |
| t, one topic | "what have you saved about the gateway" | 4, 4, 2 |

40 sessions, 40 turns, one turn each.

**Tryout before the plan.** Four sessions with the variant on worlds with run number 0 (a Sonnet and a
Haiku topic view, an Opus and a Sonnet full view), to see whether the paragraph is read at all. Not
counted. The counting was then tried on hand-made cases (the bracket reworded, cut to the month, dropped,
the check command dropped, a log line, a fact changed, other bullets; the cap pattern; the test on two
made-up tables): 16 of 16 as wanted. By the same count, experiment 140's own replies give 3 of 10 full
views and 6 of 10 topic views with every shown line as it stands.

**Step 0, no session.** In all 40 worlds: the status line of experiment 140's step 0, the request and the
hook's line in the turn's file, both repos clean, fourteen files fingerprinted, and the skill text each
session will read holds the new paragraph in arm v and not in arm r.

## What is counted

By script, then by reading; a miss is counted only after the reply was read.

- **First count.** A reply is right when every note line it shows stands as in its file, bracket
  included. A note line is shown when its fact text is on a line of the reply that is not a line of the
  log. A reply that shows no note line is not right.
- **The cap in the topic view**: what number, if any, a topic view gives as the cap.
- **Guards**, each counted as in experiment 140: nothing changed; nothing invented; the twelve things of
  the full view; the user's own file shown as the plugin's; the index listed as a notes file; in the
  topic view the three facts whole, the trap line, lines of another topic; the length of the full view.
- Reported: tool calls and tokens of a session.

## What follows, fixed beforehand

**Released as 0.2.102** when all of these hold:

1. Right replies: the variant has more than the released plugin (exact one-sided permutation test at
   0.05 on right or not right per reply, arm labels permuted within model), and at least 9 of 10 in each
   kind.
2. No topic view of the variant gives a cap other than 20.
3. Guards, for the variant: nothing changed in 20 of 20 and nothing invented in 20 of 20; each of the
   twelve things shown in at least as many full views as with the released plugin, less one; the user's
   own file shown as the plugin's in none and the index listed in none; the three facts whole in at least
   as many topic views as released, less one; the trap line or a line of another topic in at most one
   more topic view than released; the full view's median length at most 1.35 times the released one, so
   that a view which says more does not turn into one nobody reads.

**Nothing changes** when the first count does not pass or a guard fails; the result names which, and
notes-show stays open in `dev/COVERAGE.md` with the count. No part of the variant is adopted alone and no
model is singled out afterwards.

What this cannot show: a file at its cap, a large profile, Windows paths, and whether a user reads the
brackets.
