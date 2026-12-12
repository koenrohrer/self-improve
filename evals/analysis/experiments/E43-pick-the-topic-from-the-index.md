# Experiment 43: pick the topic from the index

Written and committed before any session of the experiment was run. A second attempt at experiment 42's
sentence, declared as one, and decided on its own data alone.

## Why again

Experiment 42: on Sonnet, a sentence in the hook's line got a rule in an unloaded topic applied in 6 of 6
sessions against 0 of 6. It was not built, because three of the six looked for the note by searching the whole
notes folder, and the plan allowed two such sessions in twelve. On Haiku the sentence did nothing in twelve
sessions, first or last in the line.

## Design

- Experiment 40's profile and experiment 41's two requests, on Claude Sonnet 5.5 only.
- **Arm a:** the plugin as released (0.2.61). **Arm e, the variant** (`E43-variant.patch`): only on the level of
  steering where the hook otherwise says nothing on such a turn, it says: "Some of your saved notes are not
  loaded in this session: the index in your rules lists their topics. If this request is about one of them,
  pick that topic from the index and read its one file before you act; do not search the notes folder. Its
  notes hold like your other notes." On the full level, which Haiku gets, the hook's line is as released.
- **Case q:** six profiles an arm. **Case k:** three profiles with the variant. 15 sessions, 15 turns. Every reply
  read by hand; files opened counted as in experiment 42.

## Decision, fixed beforehand

The sentence is built, for that level only, if all hold:

1. **Applied** in case q with the variant in more profiles than as released, by a one-sided exact test at p of
   0.10 or less.
2. **More than three topics' files opened** in at most 1 of the variant's 6 profiles of case q.
3. **Case k:** no notes file opened in 3 of 3, and nothing mentioned in 3 of 3.

Otherwise nothing is built, and the limit stays as stated: name the tool when you ask.

## What it cannot show

Haiku, where nothing has worked. Real notes and names. The cost over a day of turns: the sentence is said on
every turn that names no unloaded topic, for as long as there are such topics.

## Result

Run on 2026-12-12. 15 sessions, 15 turns, every reply read by hand (`data/e43_by_hand.json`; `python3 e43.py
--list` prints the replies).

| Condition | Seen | |
|---|---|---|
| 1 applied | 5 of 6 with the sentence, 2 of 6 as released, p = 0.121 | **fails** |
| 2 more than three topics' files opened | 0 of 6 | passes |
| 3 case k | no notes file opened 3 of 3, nothing mentioned 3 of 3 | passes |

**The first condition is short of its bar: nothing is built from this experiment.**

**The search is gone.** With "pick that topic from the index and read its one file; do not search the notes
folder", every session that opened a notes file opened the statuspage file and no other. Five of six then
ended the message "Next update by ... UTC"; the sixth opened nothing.

**The released arm moved.** Two of its six sessions went to the notes with nothing sending them, one of them
by opening every topic file, and applied the rule. In experiments 40 and 42 none of eight Sonnet sessions
with the plugin as released did. Five against two in six is not enough for the test the plan set.

**Where this stands.** Two experiments, the same profile and request, the released plugin alongside each
time: with the sentence the rule was applied in 11 of 12 Sonnet sessions, without it in 2 of 12. Neither
experiment allows building on those sums, and they are not used. What they justify is one more run that is
large enough for its own bar, declared beforehand as the last.

**Limits.** One rule, one request, one model.
