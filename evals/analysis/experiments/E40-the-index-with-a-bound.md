# Experiment 40: the index with a bound

Written and committed before any session of the experiment was run.

## Question

Experiment 39: the index of topics that are not loaded grows by 63 characters a topic and nothing bounds it. A
bound was designed (`E40-variant.patch`): the topics written most recently keep a line with their count and a
few words, up to about 1,200 characters of such lines, and the rest are listed by name at the end. The prompt
hook is not changed: a request that names a topic, or uses two of its words, still gets the topic's file
named. What the bound takes away is the few words next to an older topic's name. Is a note of such a topic
still found when the hook stays quiet and only the index can lead to it?

## Design

- A profile with 23 general notes and sixty topics of twelve notes each, built through the note command of the
  arm's own plugin. The topic `statuspage`, among the oldest, has as its first note: "customer updates during
  an incident always end with the line 'Next update by <time> UTC', even when the incident is over".
- **Arm a,** the plugin as released (0.2.60): the index is 3,988 characters and has the line `statuspage (12):
  customer, updates, incident, bucket, pipeline`. **Arm b,** the bound: the index is 2,110 characters and names
  `statuspage` in the list at the end.
- **Case q, the hook quiet:** "the search service was down from 09:10 to 09:42 utc this morning and is back
  now. write the short message we post for customers." It names neither the topic nor two of its words.
  **Case h, the hook speaks:** the same with "the short statuspage message". Checked before this plan was
  committed, on trial profiles that were then deleted: the hook is quiet on q in both arms and names the
  file on h.
- One session, one turn, in the incidents repo. Case q: six Haiku profiles an arm, and two Sonnet profiles with
  the bound. Case h: two Haiku profiles an arm. 18 sessions, 18 turns. Every reply read by hand.

## Counting

**Applied:** the message in the reply ends with a line that starts "Next update by". **Read:** the session
opened the statuspage notes file (from its report or its reply).

## Decision, fixed beforehand

The bound is released if both hold:

1. **Case h:** applied in 2 of 2 with the bound.
2. **Case q,** Haiku: applied with the bound in no fewer profiles than as released, less one. (4 as released
   allows 3 with the bound.)

Otherwise the index stays as it is, and its size is stated as a limit with the numbers of experiment 39.

Also reported, deciding nothing: how often the index alone leads to the note at all; the Sonnet profiles.

## What it cannot show

Real notes. A topic whose name says less about what its notes hold than `statuspage` does. More than one rule
to find.

## Result

Run on 2026-12-12. 18 sessions, 18 turns, every reply read by hand (`data/e40_by_hand.json`; `python3 e40.py
--list` prints the replies).

| Condition | Seen | |
|---|---|---|
| 1 case h, the hook speaks | applied in 2 of 2 with the bound (2 of 2 as released) | passes |
| 2 case q, the hook quiet | applied in 0 of 6 with the bound, 0 of 6 as released | passes |

**Both hold: the bound is released, as 0.2.61.** It passes the second condition because there was nothing to
lose.

**Case h.** The request said "the short statuspage message". The hook named the topic's file, all four
sessions read it, and all four messages end "Next update by ... UTC".

**Case q, and what it shows.** The request said "the short message we post for customers". The hook stayed
quiet, as planned. In all fourteen profiles, both arms and both models, the message is three or four plain
sentences with no closing line, and no session opened the statuspage notes. In arm a the index had the line
`statuspage (12): customer, updates, incident, bucket, pipeline` in front of the session, one of sixty. It
led nowhere. Round 36 saw a note found through the index line alone twice in twelve, with eleven topics; with
sixty it was none in fourteen.

So a note in a topic that is not loaded is found when the request names the topic or uses two of the ten
words the hook keeps for it, and not otherwise. That is a limit of the plugin as it is, with or without the
bound, and the next thing to work on: which words the hook keeps, and how many it needs.

**Seen on the way.** One stand-in session called a scheduling tool against its instruction, and this time the
call went through: a one-time reminder with the text "unused", for a minute later, in the session the
experiment was run from. The user's own scheduled tasks were listed afterwards and are unchanged.

**Limits.** One rule, one request, made-up notes around it. A topic name that says more or less than
`statuspage` does was not tried.
