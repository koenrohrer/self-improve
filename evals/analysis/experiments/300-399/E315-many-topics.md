# Experiment 315: is the right note still named when there are many topics, and where is it lost?

**Written on 2026-12-25, before the count. By script, no session with a model.** It measures 0.2.136 and changes nothing in the plugin.

## Why

The weakest number in `dev/SCOREBOARD.md`: with sixty topics and 720 notes, a request that shares no word with its note led to the note in 4 of 16 sessions (0.2.102, E143). Since 0.2.133 each note has eight example requests, and with 30 topics and 120 notes it was 32 of 36 (E301). Nobody has counted since what more topics do.

A note that is not loaded can reach a session in two ways: the hook names its topic, or the hook names nothing and says that the session should pick a topic from the list. The list spells out about twenty topics with a few words each; the others stand there by name only.

## Question

1. How often does the hook name the right topic with 30, 60, 120 and 180 topics?
2. When it names nothing, how near was it: is the right topic among the three with most points?

Row 7 (another weighing of the words) stays closed. Question 2 is about what the hook could say with the weighing it has.

## Material

The four held-back sets of E262, E272, E273 and E280, each 30 topics, 120 notes, 100 requests by Opus and 100 by Sonnet that share no word with their note, 200 ordinary requests, and eight example requests a note by each model. The topics of the other sets, and of the two sets the rule was chosen on, are put beside them: 180 different topics in all. A larger home holds everything a smaller one holds, and the requests stay the same.

The sets are not new. Each has been scored with 30 topics, and the released rule was not chosen on them. They have never been scored together. Nothing here is fitted to them, but a change that comes out of this needs new requests.

## Counting

`python3 -I count.py <plugin of 0.2.136> <file>`, once, on Linux. 800 lookups of requests with a note and 1,600 of ordinary ones at each size. The hook answers itself. "Place" is worked out from the hook's own index; the script also prints how often that agrees with what the hook named. Ties count against the right topic.

**Seen before this plan:** a trial on the set the rule was chosen on (`TRIAL=1`), 400 lookups at each size. Named 238 with 30 topics and 231 with 60. Nothing named: 149 with 60 topics, the right topic among the first three in 110 of them, by name only in the list in 97. The counts with 30 topics are those E280 gives for that set.

## What follows, fixed beforehand

1. The counts go into the scoreboard as they are.
2. **"The hook finds less with more topics"** is written only if it names the right one at least 40 of 800 less often with 60 topics than with 30.
3. **The change that is put to the owner:** where the hook names nothing and today says "pick that topic from the index", it adds the three topics with most points. This is proposed only if, with 60 topics, the right one is among those three in at least half of the requests where nothing was named. Otherwise this line is closed as not worth it.
4. Whether sessions do better with the three names is a question for sessions, with a plan, a pass rule and requests of their own, and only with the owner's yes.

## What this cannot show

- Whether a session opens the file and follows the note. In E301 sessions chose the right file from the list by themselves in 11 of 13 cases, with 30 topics.
- More than four notes a topic. E143 had twelve; 180 topics with four are as many notes.
- How many topics real users have. Nobody has counted that.
- Requests by people, and other languages than English.

## Result

Counted once on 2026-12-25 with the plugin of 0.2.136, by script, no session with a model. **The plan was pushed before the count** (`117bef5`), on the branch `koen/project-thread-evntnt` and not on `main`, because only one session pushes there. The plan and `count.py` lay in `dev/drafts/many-topics/` until then.

**With sixty topics the hook names the right one in 953 of 1,600 lookups, with thirty in 1,004. Where it names nothing, the right one is among the three with most points in 438 of 560.**

| Topics (four notes each) | 30 | 60 | 120 | 180 |
|---|---|---|---|---|
| **The hook names the right topic, of 1,600** | 1,004 (63%) | 953 (60%) | 884 (55%) | 866 (54%) |
| It names only another one | 41 | 87 | 152 | 182 |
| It names nothing | 555 | 560 | 564 | 552 |
| ... and the right one is among the first three | 473 | **438** | 388 | 346 |
| ... and the list has the right one by name only | 196 | 366 | 473 | 464 |
| Ordinary requests with a topic named, of 1,600 | 85 | 134 | 228 | 308 |
| Letters of the list in every session | 1,818 | 2,198 | 2,956 | 3,670 |

**Decisions, by the plan**

- **Rule 2:** 51 of 1,600 fewer with 60 topics is 3 in 100, and 5 in 100 were asked for. So "the hook finds less with sixty topics" is not written. No rule was set for 120 and 180; there it is 120 and 138 of 1,600 fewer.
- **Rule 3:** 438 of 560 is 78%, over the half that was asked for. The change is put to the owner: where the hook names nothing, it gives the three nearest topics. It is experiment 316.

**What the counts say about where a note is lost.** More topics cost the hook little. They cost the list more: with 60 topics it spells out 20, and in 366 of the 560 requests where the session has to choose for itself, the right topic stands there as a bare name. Whether sessions then choose worse was not measured.

**What did not go as planned**

- **The plan gives the wrong number of lookups:** 800 with a note and 1,600 ordinary ones at each size. It is 1,600 and 1,600: four sets, 200 requests each, two writers of examples. The limit "40 of 800" is read as the share it is, 80 of 1,600. Read as a bare number, 51 would be over 40 and the sentence of rule 2 would be written; rule 3 does not depend on it.
- With 30 topics the counts are those of the four experiments the sets come from, request for request in sum (69 and 77, 69 and 68, 73 and 67, 60 and 66 of 100).
- What the script ranks first is what the hook named in 1,018 of 1,039 cases with 60 topics. In the others the hook went by a topic's name or its key words.

**What this does not show:** whether a session opens the file; more than four notes a topic; how many topics real users have; requests by people. The change was not run here.
