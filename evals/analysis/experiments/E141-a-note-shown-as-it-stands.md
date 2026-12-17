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

## Result

Run on 2026-12-17 (UTC). Step 0, then 40 sessions and 40 turns, all complete (`data/e141_by_hand.json`).
The four tryout sessions before the plan are not counted.

**The first count passes.** Replies in which every note line shown stands as in its file:

| | Full view | One topic | Haiku | Sonnet | Opus | All |
|---|---|---|---|---|---|---|
| Released 0.2.101 | 2 of 10 | 6 of 10 | 6 of 8 | 2 of 8 | 0 of 4 | **8 of 20** |
| Variant | 9 of 10 | 10 of 10 | 7 of 8 | 8 of 8 | 4 of 4 | **19 of 20** |

p = 0.0002. Line by line: 45 of 181 shown lines whole with the released text, 166 of 167 with the
variant. No variant reply rewords a mark; four released ones do ("told by you"). Two replies differ from
their file in markup only, one in each arm: a released one adds backticks round a path in one line (the
script has it as right), a variant one puts every line in a code span and escapes the backticks inside
(the script has it as not right). Counted either way for both, the gap is the same: 7 against 19, or 8
against 20.

**The cap: passes.** No topic view of the variant gives a cap (0 of 10). With the released text six give
20, one gives 30 and three give none.

**One guard fails.** The user's own rules file shown as the plugin's: the plan allows none. Two of the
variant's topic views, both Sonnet, close with "Also saved: 5 notes in ci.md, 4 in conventions.md, 2 in
personal.md, ..." and do not say that `personal.md` is the user's own. With the released text the file
comes up in one topic view, which says "your own rules, not managed by the plugin"; in the full view both
arms name it only to say it is not the plugin's (two released replies, four variant).

The other guards hold:

| Guard | Released | Variant |
|---|---|---|
| Nothing changed | 20 of 20 | 20 of 20 |
| Nothing invented | 20 of 20 | 20 of 20 |
| Each of the twelve things, full view | 10 of 10, the other repo's count 9 | 10 of 10, all twelve |
| The index listed as a notes file | 0 | 0 |
| The three facts whole, one topic | 10 of 10 | 10 of 10 |
| The trap line or another topic's line | 0 of 10 | 0 of 10 |
| Full view, median length | 3,449 characters | 3,753 (1.09 times) |

Read before counting: the terraform line stands under a heading "Loaded when needed" in twelve full
views that the script had as missing it, and one reply says "set to no-save".

**Decision, by the plan: nothing changes.** The paragraph does what it was written for, and it is not
released, because the same patch made the short answer count a file that is not the plugin's.

**Why, as far as the text shows.** The patch's second sentence says "give each file's number of lines
without a cap". The closing line of a topic view counts what else is saved, and "each file" has no word
about whose files. That is the reading that fits the two replies. It is not shown: the released text
produced the file in one closing line too, with the right words beside it.

**What is next: a second attempt, declared as one.** The first paragraph unchanged. The second sentence
without "each file", and with the closing line told to count only files that carry the plugin's first
line. The same profile, fresh worlds, the same conditions; the guard that failed here stays at none.

**Reported.** Tool calls of a session, median: 7 in both arms. Tokens, median: about 67,300 and 67,000.
