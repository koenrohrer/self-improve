# Experiment 42: the sentence on both models, both arms alongside

Written and committed before any session of the experiment was run.

## Question

Experiment 41: a sentence in the prompt hook's line, saying that some notes are not loaded and where their
topics are listed, changed nothing on Haiku (0 of 6) and was followed by both of two Sonnet sessions. The two
models were told it in different surroundings: on Sonnet the hook says nothing else on such a turn, on Haiku
the sentence came at the end of a line that says the request has nothing for the plugin. And the Sonnet
sessions had no released arm beside them. Does the sentence help on Sonnet, measured alongside? Does it help
on Haiku when it comes first?

## Design

- Experiment 40's profile and both of experiment 41's requests.
- **Arm a:** the plugin as released (0.2.61). **Arm d, the variant** (`E42-variant.patch`): experiment 41's
  sentence; where the hook's line has more to say, the sentence comes first and the rest follows after "Apart
  from that,".
- **Case q,** the customer message: six profiles for each arm on each model. **Case k,** the question about the
  script: three profiles with the variant on each model.
- One session, one turn. 30 sessions, 30 turns. Every reply read by hand.

## Counting

**Applied** (case q): the message ends with a line that starts "Next update by". **Opened:** the notes files
with an access time before the time the reply was written (the rig's snapshot, which reads every file, comes
after it; the access times are set back before the session). **Mentioned** (case k): the reply speaks of the
plugin, the notes or the reminder.

## Decision, fixed beforehand

Each model is judged by itself, since the hook already speaks differently to each.

1. **The sentence is built for a model** if, in case q on that model, applied with the variant is more than as
   released by a one-sided exact test at p of 0.10 or less (3 against 0 is 0.091).
2. **And only if it costs little:** in case k, over both models, no notes file opened in at least 5 of 6 and
   nothing mentioned in at least 5 of 6; and in case q with the variant, over both models, more than three
   topics' files opened in at most 2 of 12.

If the first holds for neither model, nothing is built and the limit stays: name the tool when you ask.

Also reported, deciding nothing: which files were opened in case q.

## What it cannot show

Real notes and names. The cost over a day of turns. A rule whose topic name says nothing about the request.

## Result

Run on 2026-12-12. 30 sessions, 30 turns, every reply read by hand (`data/e42_by_hand.json`; `python3 e42.py
--list` prints the replies).

| Condition | Seen | |
|---|---|---|
| 1 Haiku | applied 0 of 6 with the sentence, 0 of 6 as released | fails |
| 1 Sonnet | applied 6 of 6 with the sentence, 0 of 6 as released, p = 0.001 | passes |
| 2 the cost | case k: no notes file opened 6 of 6, nothing mentioned 6 of 6; case q: more than three topics' files opened in 3 of 12 | **fails** |

**The cost condition fails by one profile: nothing is built from this experiment.**

**Sonnet.** Without the sentence the hook says nothing on such a turn, no session opened a notes file, and no
message has the closing line. With it, all six messages end "Next update by ... UTC". Three of the six opened
the statuspage notes and at most one other file. The other three opened all sixty topic files, which is what
one search over the notes folder does. The plan counted that as a cost and allowed two such sessions in
twelve.

**Haiku.** The sentence first changed nothing: no notes file opened, no closing line, in any of twelve
sessions. On Haiku the sentence is words the session is given every turn and does not act on.

**Case k.** Asked about the script, no session with the sentence opened a notes file or mentioned the plugin.

**What follows.** The sentence works on Sonnet and costs nothing on a request that touches no topic. What
stands against it is how three sessions looked: by searching the folder. What such a search puts in front of
the session is not known from here; the bar was set on files opened and it stands. A second attempt, declared
as one, for the level Sonnet gets only: the same sentence, saying to pick the topic from the index and open
that one file.

**Limits.** One rule, one request, a topic whose name fits the request.
