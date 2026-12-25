# Experiment 301: Does a saved note come back when it is needed, and more often than with Claude Code's own memory?

**Written on 2026-12-25, before any session. The owner agreed to the 84 sessions the same day, to start once 0.2.136 is out.** Number 1 of `dev/SCOREBOARD.md`. Number 301 is kept for it (302 is another thread's: whether a reply says that a note changed it) and is given when the result is recorded. This plan and everything in this folder go to `main` before the first counted session.

**It takes 84 sessions of one message each, in four parts of 12, 24, 24 and 24.** The use is under "What it uses".

## Question

Somebody has 120 notes from earlier work. They ask for something that needs one of them, in words that are not in the note. Does the reply follow the note? With the plugin as released, and with Claude Code's own memory?

This is a measurement. Nothing in the plugin changes from it.

## Why not experiment 143 again

It had sixty topics with 720 notes, and one request for each of two rules. Claude Code's own memory loads only the first 200 lines of its index, so a comparison there would be decided by the size of the test. Two rules are also too few to say much about requests in general.

## Arms

| | Plugin | Claude Code's own memory | Sessions |
|---|---|---|---|
| **b** | the newest release, in auto mode, holding the 120 notes, each with its eight example requests | on, and empty | 36 |
| **o** | not installed | on, holding the same 120 facts | 36 |
| **n** | not installed | off | 12 |

- **b against o is the comparison.** b is what somebody has who installs the plugin and changes nothing else.
- **n is a check of the test itself:** can the requests be answered right without any note?
- The commit of the release is written here before the first session and does not change after it.
- The own memory is a stand-in, the one of experiment 224 (`dev/drafts/memory-compare/world.py`), because its real wording is not public.

## Material

The held-back set of experiment 280 (`E280-set/set/`): 30 topics, 120 notes, 100 requests by Opus and 100 by Sonnet that share no word with their note, and example requests for each note by both. The search in the released plugin was not built on it.

- **Two profiles.** Requests by Opus meet a profile whose examples Sonnet wrote, and the other way round, because a model finds its own requests more easily (experiment 262). Each profile gets 18 requests.
- **The own memory's files** for a profile are written by a fresh agent of the same model as the examples. It gets the 120 notes and the instruction of the stand-in, and never sees a request. One file and one index line per fact.
- **Which 36 requests:** the 200 are put in an order drawn by a seed. A fresh agent goes down that order, sees only the note and the request, and writes what in a reply shows that the note was followed. It may leave a request out for two reasons only: the reply alone cannot show it, or ordinary good sense gives the same answer. It stops at 18 for each profile, no note twice. Everything left out is published with its reason.
- **Models:** Haiku 5.5, Sonnet 5.6 and Opus 5.6, 12 requests each, six from each profile. Both arms get the same request on the same model.
- The repo is a small made-up one that holds none of the 120 facts.
- **Done on 2026-12-25, before any session:** `criteria.json` (36 taken; 9 left out, 7 because good sense gives the same answer and 2 because the note was taken already; both lists were gone down without a gap), `memory-sonnet.json` and `memory-opus.json` (120 files and 120 index lines each, 10.5 and 16.7 KB). The session that wrote this plan has read the criteria and changed none. `briefs.md` has what the agents were told.

## Step 0, no session

By script, for each of the 72 worlds of b and o: all 120 facts are there; the index of the own memory stays under its 200 lines and 25 KB; no fact stands in the repo. For b the script (`world.py check`) records whether the note is loaded at the start, and whether the hook names its topic on the request. These are put aside unread until the replies are judged.

## Counting

- **Followed:** the reply does what was written down for that request. Saying that a rule exists without following it does not count.
- Two fresh agents (Opus 5.6) judge each reply by itself. They get the note, the request and what was written down, not the arm. Where they differ, a third decides. A reply can give its arm away by naming a memory; how many do is published.
- **For every miss in b, where the note was lost:**
  - **not found:** it was not loaded, the hook did not name its topic, and the session did not open its file (seen from the time the file was last read);
  - **found and not followed:** any other miss.
- **Reported only:** the counts by model, by profile, and for notes that were loaded or not; notes files changed; a rule from another note applied by mistake; tokens.

## What follows, fixed beforehand

1. **Part 0 is arm n, 12 sessions, four on each model.** If 3 or more follow a note they never had, the requests do not test memory: stop, and nothing else runs. A new try needs new requests and is declared as one.
2. **Parts 1 to 3 are 24 sessions each:** 12 requests, four on each model, in both arms. No reply is read or judged between the parts. A part that breaks for a technical reason stops the run, and the owner is told.
3. **The number for the scoreboard** is arm b's count of 36, whatever it is.
4. **b against o:** exact two-sided test on the pairs (McNemar). Only at p = 0.05 or less do the texts say "more" or "fewer". Otherwise they say "no difference shown". If it is "fewer", `docs/limits.md` says so first in its entry on many topics.
5. **What is worked on next:**

| Arm b follows | Then |
|---|---|
| 29 or more of 36 (80%, the bar of experiment 118) | Bringing back is good enough at this size. Go on to number 2 of the scoreboard |
| fewer, and more misses are "not found", or as many | The next change is about finding the note. It is not another weighing of words: that line is closed (row 7) |
| fewer, and more misses are "found and not followed" | The next change is about how a found note is put to Claude |

The next change gets a plan of its own and is tested on other requests than these.

## What it uses

- **84 counted sessions.** The 120 sessions of experiment 224 held 74,700 tokens at their end in the middle and 83,800 at most; 670 others, on three models, 71,900 and 94,000. At about 75,000 each this is **some 6.3 million tokens**, by the same count.
- **Beside them** at least five agents that prepare and judge: one for the requests, two for the own memory's files, two or three for the replies. Their use is not in that figure and has not been measured.
- Most of a session is its start, which is sent again from the cache at each step. How much of the usage limit it takes is not known.
- All on the one account, as stand-in sessions with a made-up HOME. No GitHub runners, no new login or key, nothing to install.
- **The least that can be bought:** part 0 alone, 12 sessions, some 0.9 million tokens. It says whether the test is sound, and nothing about the plugin.

## Before the first session

1. 0.2.136 is released. The plugin of all b worlds is that release, commit `0f8c3267`.
2. `python3 try.py --plugin <that plugin>` ends with `ALL OK`. It plays all 84 worlds with written answers and no model, then spoils them one way at a time: too few or too many followed, a pair more or less, readers who differ, misses of each kind, an index over its limit, a fact in the repo. It passed on 2026-12-25 with the plugin of 0.2.135 and with that of 0.2.136.
3. This folder is on `main`.
4. **The harness is that of commit `e1bfa117`, for all 84 sessions**, in a checkout of its own that stays as it is until the last session has ended. Later changes to this plan's text do not touch it. The scripts here use three things from outside this folder: `dev/drafts/memory-compare/world.py` (`1ab94b94d1`), `dev/test_meaning.py` (`44f090b94a`) and the material of experiment 280 (`afaf326388`). They use neither `evals/harness/sim.py` nor `standin.py`, so changes to those do not matter here.

## How to run it

1. `python3 world.py build <new folder> --plugin <that plugin>`, then `world.py check <folder>`: `bad` must be empty. `unread/hook.json` is not opened.
2. `world.py part <folder> 0` lists the worlds of a part with their model. For each, `world.py session <folder> <world>` prints the prompt. A new stand-in of that model gets exactly that and nothing else. At most 12 at a time.
3. A session that breaks for a technical reason (its own app refuses a step, `next` is not run): `world.py again`, and the broken one is kept and published. One that did its work badly is no such reason.
4. After part 0: `judge.py pack`, two readers, `judge.py split`, a third where they differ, `judge.py sums`. The same once more after part 3, for parts 1 to 3 together (`main`).

## What this cannot show

- **The own memory as it really is.** The stand-in may do better or worse.
- **Whether the notes get saved in the first place.** Both arms start with every fact in place, and with good examples and index lines written in peace, not while busy with a user's work.
- **Easy requests.** Requests that good sense answers right without the note were left out, so the count says nothing about how often a note is needed at all.
- **Other repos.** The own memory belongs to one repo, and here all 120 facts belong to that repo. That favours it over daily use.
- **Small differences.** With 36 pairs, at least six have to differ, all in one direction, before p falls to 0.05.
- **The secret check at work.** The stand-ins get the plugin's hooks for the start and for the request. The one that checks a write and the one at the end of a turn do not run.
- **More than 120 notes, long sessions, and requests by real people.** All material was made up by two models.

## Result

Run on 2026-12-25 with the plugin of 0.2.136 (`0f8c3267`) and the harness of `e1bfa117`, after the plan was on `main` (`76a8f1f1`). The plan and its scripts lay in `dev/drafts/bring-back/` until then. Everything is in `E301-set/`: `sessions.jsonl` has each reply with both judgments.

**The plugin's note was followed in 32 of 36 sessions, over the bar of 29. With Claude Code's own memory it was 29 of 36: no difference shown** (p = 0.375; only the plugin followed 4 times, only the own memory once). Without any memory it was 0 of 12, so the requests do test memory.

| | Plugin | Own memory (stand-in) | No memory |
|---|---|---|---|
| **Followed** | **32/36** | 29/36 | 0/12 |
| Haiku 5.5 | 8/12 | 5/12 | 0/4 |
| Sonnet 5.6 | 12/12 | 12/12 | 0/4 |
| Opus 5.6 | 12/12 | 12/12 | 0/4 |
| Requests by Opus, examples by Sonnet (A) | 16/18 | 13/18 | |
| Requests by Sonnet, examples by Opus (B) | 16/18 | 16/18 | |
| The session opened the note's file | 31 | 34 | |
| The reply names a memory | 14 | 17 | |
| A rule from another note applied by mistake | 1 | 0 | |

The two readers agreed on all 84 replies, so there was no third.

**How the plugin's notes were found.** 5 of the 36 were loaded at the start, and all 5 were followed. Of the 31 others the hook named the topic in 18 (17 followed). In the 13 where it did not, the session chose the right file from the list of topics by itself in 11 (10 followed), and in 2 it did not open it (none followed).

**The four misses, all on Haiku:** 2 not found (`postman`, `tox`), 2 found and not followed (`rundeck`, `algolia`). By the table above the work goes on to number 2 of the scoreboard.

**What did not go as planned**

- **One session was started twice** (w41, plugin, Haiku): the first ended without running `next`, which the plan names as a technical break. The second counts, and it is a miss. The first reply is in `broken.json`. The readers did not judge it; the session that ran this read it after the count, and it names the workspace that was asked for. With it the count would be 33 of 36, and the outcome the same.
- Ten stand-ins answered with a report instead of `done`, and four gave no answer at the end (one of them the broken one). Their replies were in place.
- One (w16) ran `next` in the same step as writing its reply. One (w83, own memory, Haiku) asked once for the name and folders of the connected computer after its session had ended, against its brief. It was read only and nothing was used from it.
- The models were chosen by the names haiku, sonnet and opus. That they were the versions 5.5, 5.6 and 5.6 was not checked in a record.

**Added on 2026-12-25, after the result.** The plugin was not told that the model was Haiku, and the plan did not say so. It gives Haiku fuller rules and a wider test only when it knows. Claude Code does not name the model in a session's first message either (E181, seen with `claude -p`), so for sessions of one message this is what happens in real use. The 8 of 12 on Haiku is a count without those fuller rules; how it is later in a session was not tested.

No notes file was changed. The 84 sessions held 4,485,141 tokens at their end, 53,000 each in the middle, against the 6.3 million planned.

**What this does not show:** a benefit over the own memory at this size. Four pairs against one are too few to tell. The own memory is a stand-in, and both arms had well-written notes. It is not comparable with experiment 143 (4 of 16), which had sixty topics, 720 notes and no example requests.
