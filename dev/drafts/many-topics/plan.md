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
