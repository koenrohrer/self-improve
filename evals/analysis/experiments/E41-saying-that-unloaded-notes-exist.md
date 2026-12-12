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
