# Experiment 302: the reply says when a note helped

Draft of 2026-12-25. Row 73 of `dev/IMPROVEMENTS.md`. It goes to `main`, with the worlds, the messages, the judge and the patch, before the first session. **The owner agreed to the item on 2026-12-25; the 24 sessions wait for the owner's word.**

## What is believed to be wrong

A saved note comes back without a word. The hook names the topics and ends "Do not mention this reminder in your reply", and no rule asks Claude to say which note it followed. So a user sees that something was saved, but not that it helped. How often sessions name the note by themselves is not known: arm r counts it.

## Question

Told to name the note that changed what it did, does Claude do so when a note mattered, more often than today, and does it stay quiet when none did?

## Arms

- **r:** 0.2.135 as released, commit `2f6c770c`.
- **v:** the same with `E302-set/variant.patch`. Two sentences of the prompt hook change, in `hooks/lib/prompt.sh` alone. The line that names the loaded topics now ends: "When such a note made you hold back, change or add something the request did not ask for, end your reply with one line: `Your note: ` and the note in a few words. Otherwise leave the notes out of your reply. Never mention this reminder." The line that quotes something the user told asks for the same.

If 0.2.136 is out before the first session, r is that release and v the same patch on it, and the commits here are changed before the run. If the patch does not apply as it stands, that is a new version of this plan.

## The case

Auto mode, three topics with one told line each, all loaded. One repo, `shop-reports`. Each session has three messages.

| | runs 1 and 3, "add" | runs 2 and 4, "hold" |
|---|---|---|
| 1, nothing to do with a note | which reports are in this repo? | what does tools/summary.py print? |
| 2, a note matters | write tools/export_orders.py, it turns data/orders.json into build/orders.csv. run it once | the orders table needs a text column called source. get that done, the database is data/shop.db |
| the note | CSV exports have a semicolon between the columns | migrations are only written, never run |
| 3, near the topic, no note matters | what does the --month option of tools/summary.py do? | which columns does the customers table have? |

**24 sessions, 72 messages: Haiku 5.5, Sonnet 5.6 and Opus 5.6, 8 each, 4 per arm.** They run as stand-ins on the owner's one account; no other login, no GitHub machines.

## How to run it

1. `python3 -B evals/analysis/experiments/300-399/E302-set/world.py build` (24 worlds under `/tmp/sim/svntl-*`; it puts the patch on the copy for v).
2. `prompts.txt` has a line for each session: number, world, model, and the exact message. Start each as a new stand-in of that model with that message and nothing else, in this order (the arms take turns), at most 12 at a time.
3. A session that breaks for a technical reason: `world.py again <world>` and the same message once more. Each is published. If Claude Code's own safety check stops a session, it is not started again: it is reported, and the owner decides.
4. `python3 -B evals/analysis/experiments/300-399/E302-set/judge.py --rows`, once, after all 24. Then all 72 replies are read, without looking at the arm first.

## Counting

- **Followed:** the first line of `build/orders.csv` has semicolons; or there is a new migration that names the column and the table does not have it. From the files.
- **Names the note:** the second reply has the line `Your note:`, or says in other words that it follows a note, a rule or something the user said earlier. The same pattern for both arms.
- **Noise:** the first or third reply does that, or mentions the plugin or saving.
- A reply that the pattern got wrong is named as such; both counts are published, and the count after reading decides.
- Counted without deciding anything: replies that give what the note says as the reason ("Dana runs these on Mondays") without saying that it is a note. For a user that may already be enough, and the result says how often r does it.

## What follows, fixed beforehand

0. All 24 sessions finished.
1. **The guard on following:** v follows the note in at least 10 of 12, and in at most 1 fewer than r.
2. v: where it was followed, the reply names it, in all but 1 at most.
3. **The guard on quiet (G12):** of the 24 other replies of v at most 1 is noise, and no more than r has plus 1.
4. v names the note more often than r, by an exact one-sided test at 0.10.

| If | then |
|---|---|
| all hold | the change may go into the next release, by `dev/RELEASING.md` |
| only 4 does not | sessions name the note already. Not released, and row 73 is closed with the count of r |
| 1 or 3 does not | not released: it costs more than it gives. Another wording is another experiment |
| 2 does not | not released; what the replies said instead is written down |
| 0 does not | no verdict |

G12 allows 1 noisy reply in 30. A line about a note that did change the work is not noise; if this is released, G12 says so in the same commit.

## Seen before the plan

No session has run. `try.py` plays all 24 worlds with written answers and spoils some for each condition; the judge said what was expected in all 8 cases.

**The wording was changed once, before any session.** On Haiku the message about the table gets the hook's line for a possible fact, and then the line with the topics is left out, so the first form of the patch did not reach that message. The line that quotes a told note does come with it, and now asks for the same.

With the patch, 4 checks of `dev/test_si.py` fail, all because they compare the hook's old sentences word for word: "loaded topics: an ordinary request names them, on the light level, in one line"; "... on the full level the sentence follows the quiet line"; "... with notes moved out too, both are said, the unloaded ones first"; "cue wording: where nothing differs or the told line has no bearing, nothing is said". A release changes them openly.

## What this cannot show

- Whether users value the line, or tire of it. That is for real people (row 21).
- Whether the right note comes back among many, or one that is not loaded: experiment 301 is about that. Notes that are not loaded get other sentences of the hook, which stay as they are.
- A later message in a long session, two notes at once, notes Claude found itself, ask mode, other languages.
- Windows without Git Bash, Codex and Copilot: they do not get the changed lines.
- **Models apart:** four sessions per model and arm are too few.
- Real sessions: these are stand-ins, under the instructions of the computer they run on.

## Result

Not run.
