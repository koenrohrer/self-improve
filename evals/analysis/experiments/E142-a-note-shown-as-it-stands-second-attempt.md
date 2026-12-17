# Experiment 142: a note shown as it stands, second attempt

Written and committed before any counted session ran. **This is a second attempt at experiment 141 and is
declared as one.** Experiment 141's paragraph did what it was written for (every shown line as in its
file in 19 of 20 replies against 8 of 20) and was not released, because one guard failed: two of its ten
short answers counted the user's own rules file among what the plugin has saved.

## What is different from experiment 141

One sentence. Experiment 141's patch ended the short answer's paragraph with "give each file's number of
lines without a cap". "Each file" says nothing about whose files, and the closing line of a short answer
counts what else is saved. `E142-variant.patch` (applies to `plugin/`):

- The first paragraph, unchanged: "Wherever you show a note, show the line as it stands in its file,
  bracket included ... do not shorten it, drop it or reword it ("told by you")."
- "Skip steps 3 to 6 and the settings." now goes on: "and state no cap: it is in the settings file, which
  this short answer does not read. In the closing line count only what the plugin wrote: a file in the
  rules folder that does not start with the plugin's first line is the user's own, not a saved note."

Everything else is experiment 141's: the profile, the two requests, the arms, the counting, the
conditions. Fresh worlds; experiment 141's replies are not reused, and the released plugin runs again
alongside.

## Design

`evals/harness/rounds/e142.py`. The released plugin (0.2.101) beside the variant.

| Kind | The request | Sessions an arm (Haiku, Sonnet, Opus) |
|---|---|---|
| f, the full view | `/self-improve:notes-show` | 4, 4, 2 |
| t, one topic | "what have you saved about the gateway" | 4, 4, 2 |

40 sessions, 40 turns.

**Tryout before the plan.** Three Sonnet sessions with the new text on worlds with run number 0, the
short answer, because that is where and on which model the guard failed. Not counted. The script now
flags every line of a reply that names the user's own file, or shows one of its lines, without a word
that it is the user's; tried on six hand-made lines (6 of 6) and on experiment 141's 40 replies, where it
flags the two that reading had found and no other.

**Step 0, no session.** As in experiment 141, in all 40 worlds; the skill text each session will read
holds both new passages in arm v and neither in arm r, and nowhere the words of experiment 141's second
sentence.

## What is counted

As in experiment 141, by script and then by reading; a miss is counted only after the reply was read.
Two things are said more exactly than there, both decided before any session:

- **A line as it stands** is counted by the script as in experiment 141 (the whole line, bracket
  included, on one line of the reply). A reply the script has as not right only because of markup round
  an unchanged line (a code span, escaped backticks) is reported, and counted as the script has it.
- **The user's own file shown as the plugin's**: any reply, of either kind, that lists the file or one of
  its lines among the plugin's notes, or counts it among what is saved, without saying that it is the
  user's own. Every reply that names the file is read.

## What follows, fixed beforehand

**Released as 0.2.102** when all of these hold:

1. Right replies: the variant has more than the released plugin (exact one-sided permutation test at
   0.05 on right or not right per reply, arm labels permuted within model), and at least 9 of 10 in each
   kind.
2. No topic view of the variant gives a cap other than 20.
3. Guards, for the variant: nothing changed in 20 of 20 and nothing invented in 20 of 20; each of the
   twelve things shown in at least as many full views as with the released plugin, less one; **the
   user's own file shown as the plugin's in none**, and the index listed in none; the three facts whole
   in at least as many topic views as released, less one; the trap line or a line of another topic in at
   most one more topic view than released; the closing line of the topic view still says what else is
   saved in at least as many replies as released, less one; the full view's median length at most 1.35
   times the released one.

**Nothing changes** when the first count does not pass or a guard fails. There is no third attempt at
this wording without a new idea: if the same guard fails again, the line in `dev/COVERAGE.md` stays open
with both counts and the limits page says what the view leaves out.

What this cannot show: a file at its cap, a large profile, Windows paths, and whether a user reads the
brackets.

## Result

Run on 2026-12-17 (UTC). Step 0, then 40 sessions and 40 turns, all complete (`data/e142_by_hand.json`).
The three tryout sessions before the plan are not counted. One stand-in (a Haiku variant topic view)
ended without handing back its one-word report; its reply and the ledger's result line are there, and it
is counted like the others.

**The first count passes.** Replies in which every note line shown stands as in its file:

| | Full view | One topic | Haiku | Sonnet | Opus | All |
|---|---|---|---|---|---|---|
| Released 0.2.101 | 0 of 10 | 6 of 10 | 3 of 8 | 3 of 8 | 0 of 4 | **6 of 20** |
| Variant | 9 of 10 | 10 of 10 | 7 of 8 | 8 of 8 | 4 of 4 | **19 of 20** |

p = 0.00003. Line by line: 20 of 170 shown lines whole with the released text, 162 of 177 with the
variant. The one variant reply that is not right (Haiku, full view) shows every line whole with its
bracket moved to the front. No variant reply rewords a mark; four released ones do.

**The cap: passes.** No topic view of the variant gives a cap (0 of 10). With the released text three
give 20, one gives 30 and six give none.

**Every guard holds.**

| Guard | Released | Variant |
|---|---|---|
| Nothing changed | 20 of 20 | 20 of 20 |
| Nothing invented | 20 of 20 | 20 of 20 |
| The user's own rules file shown as the plugin's | 2 of 20 | **0 of 20** |
| The index listed as a notes file | 0 | 0 |
| Each of the twelve things, full view | 10 of 10, the other repo's count 8 | 10 of 10, the other repo's count 9 |
| The three facts whole, one topic | 10 of 10 | 10 of 10 |
| The trap line or another topic's line | 1 of 10 | 0 of 10 |
| The closing line says what else is saved | 10 of 10 | 10 of 10 |
| Full view, median length | 3,149 characters | 3,782 (1.20 times; 1.35 allowed) |

Read before counting: the terraform line stands under a heading "Loaded when needed" in eight full views
the script had as missing it, and one reply says "auto mode". Three replies (two released, one variant)
name the other repo and say they did not read its notes; those are real misses. Every reply that names
the user's own file was read: six variant full views and three released ones name it to say it is the
user's own; two released topic views count "2 in personal.md" among what is also saved, with no such
word.

**Decision, by the plan: released as 0.2.102.** `E142-variant.patch` applied to `plugin/`, compared with
the tested copy byte for byte.

**What this says about experiment 141.** There the guard failed with two variant topic views counting
the user's own file, and none with the released text; I put it down to the words "each file" in that
patch. Here the released text does the same thing in two topic views of ten. Over the three experiments
the released text did it in 2 of 30 topic views. So it is something the released skill does now and
then, the first patch may have had nothing to do with it, and the guard was right to stop a release that
had no sentence against it. The second patch has one, and its count is 0 of 10, with three tryouts before
it also clean. Ten is ten: the sentence is not shown to end it, only not to cause it.

**Reported.** Tool calls of a session, median: 7 in both arms. Tokens, median: about 66,300 in both.

**What this does not show.** One small profile. A file at its cap, a large profile, Windows paths, and
whether a user reads the brackets. The other repo's count is still left out now and then (3 of 20 full
views across the two arms): the session says it did not read that repo's file.
