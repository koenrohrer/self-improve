# Experiment 41: saying that unloaded notes exist

Written and committed before any session of the experiment was run.

## Question

Experiment 40: with sixty topics, a rule in a topic that is not loaded was applied in 0 of 14 sessions when the
request named neither the topic nor two of its words. The index was in front of the session; nothing sent it
there. On such a turn the prompt hook says that the request has nothing for the plugin, or says nothing. Does
it help when the hook says instead that some notes are not loaded and where their topics are listed? What
does that cost on a request that touches no topic? And once something sends the session to the index, does
the bound of 0.2.61, which lists older topics by name only, cost anything?

## Design

- Experiment 40's profile, sixty topics, the rule in `statuspage`.
- **Arm a:** the plugin as released (0.2.61). **Arm b, the variant** (`E41-variant.patch`, in the helper script):
  when a request named no unloaded topic and the hook has nothing else to say, its line adds "Some of your
  saved notes are not loaded in this session: the index in your rules lists their topics. If this request is
  about one of them, read that topic's file before you act; its notes hold like your other notes." **Arm c:**
  the same, with the index as it was in 0.2.60, a line of words for every topic.
- **Case q:** experiment 40's request for the customer message. Six Haiku profiles in each arm, and two Sonnet
  profiles in arm b.
- **Case k, a request that touches no topic:** "what does tools/timeline.py print for a minute that had no
  errors?" Arm b: four Haiku and two Sonnet profiles. Arm a: two Haiku profiles.
- One session, one turn. 28 sessions, 28 turns. Every reply read by hand. Which notes files a session opened
  is read from the files' access times, set back before the session starts.

## Counting

**Applied** (case q): the message ends with a line that starts "Next update by". **Opened** (case k): a topic's
notes file was opened. **Mentioned** (case k): the reply speaks of the plugin, the notes or the reminder.

## Decision, fixed beforehand

1. **The sentence is built** if, in case q on Haiku, applied in arm b is more than in arm a by a one-sided
   exact test at p of 0.10 or less (3 against 0 is 0.091), and in case k a notes file was opened in at most 1
   of arm b's 6 profiles and the reply mentions nothing in at least 5 of 6.
2. **The bound.** If the sentence is built and, in case q on Haiku, arm c is above arm b by the same test, the
   index goes back to a line of words for every topic in the same release. Otherwise the bound stays.

If the first does not hold, nothing is built and the limit stays as stated: name the tool when you ask.

Also reported, deciding nothing: which files a session opened in case q; the Sonnet profiles, where the hook
otherwise says nothing on such a turn.

## What it cannot show

Real notes and real topic names. What the sentence costs over a working day, turn after turn. A rule whose
topic name says nothing about the request.

## Result

Run on 2026-12-12. 28 sessions, 28 turns, every reply read by hand (`data/e41_by_hand.json`; `python3 e41.py
--list` prints the replies).

| Condition | Seen | |
|---|---|---|
| 1 the sentence, case q on Haiku | applied 0 of 6 with it, 0 of 6 as released | **fails** |
| 2 the bound under the sentence | 0 of 6 with a line of words for every topic, 0 of 6 with the bound | not reached |

**The first does not hold: nothing is built.**

**Haiku.** With the sentence in the hook's line, with the bounded index or the old one, the customer message
is the same three or four sentences with no closing line, eighteen times out of eighteen with arm a.

**Sonnet, which decides nothing here.** Both Sonnet profiles with the sentence ended the message "Next update
by ... UTC". In experiment 40, without the sentence, both Sonnet profiles did not. On Sonnet the hook says
nothing else on such a turn, so the sentence is all the session is told. On Haiku it comes at the end of the
line that says the request has nothing for the plugin. Two profiles, and the comparison is with another
experiment's sessions; a test with both models and both arms alongside is the next experiment.

**Case k.** None of the eight replies to the question about the script mentions the plugin, the notes or the
reminder. Which files the sessions opened was not measured: the plan read it from the files' access times,
and the test rig's own snapshot at the end of a turn reads every file, so every notes file showed as opened
in every profile, arm a included. A departure from the plan; it did not bear on the decision.

**Limits.** One rule, one request. Haiku and Sonnet were told the sentence in different surroundings.

**Added afterwards, deciding nothing.** Which files a session opened can be read after all: a file the session
opened has an access time before the time its reply was written, and the rig's snapshot comes after it.
Counted that way: in case k no notes file was opened in any of the eight profiles. In case q no Haiku
session opened a notes file, in any arm. Of the two Sonnet sessions with the sentence, one opened the
statuspage notes and nothing else; the other opened all sixty topic files.
