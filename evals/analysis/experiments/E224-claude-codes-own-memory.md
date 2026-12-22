# Experiment 224: next to Claude Code's own memory

This plan was first published on 2026-12-21, before the first session, as `dev/drafts/memory-compare/plan.md` (commit 9edaccbf). It got its number afterwards.

Written and put on `main` before the first session runs, together with the scripts in this folder (`kits.py`, `world.py`, `judge.py`, `try.py`), the judge's guide and the texts for every outcome. **It has no experiment number yet: the number is given when the result is recorded**, because the repo's checks allow one planned experiment at a time and others are in line. What counts is that the plan was public before the run, and the commit shows that. Item 23 of `dev/IMPROVEMENTS.md`. The owner allowed test sessions on 2026-12-21 and asked for the first half the same day.

## Question

Claude Code keeps notes of its own ("auto memory", on by default). When somebody tells it a rule, does the next session keep it, does a correction arrive, and does "undo that" work: with the plugin, with Claude Code's own memory, and with both?

## Arms

- **m, own memory:** Claude Code without the plugin.
- **b, both:** the plugin beside it. This is what somebody has who installs the plugin and changes nothing else.
- **p, plugin:** the plugin, with the own memory switched off.

**b against m is the comparison that counts:** it says what installing the plugin adds. p against m says which of the two does the job better alone, b against p whether they disturb each other.

The plugin is the released 0.2.125, commit dcb379f, in all arms and in both halves, whatever is released meanwhile. It is in auto mode and has been in use for a while (no welcome). A new install asks before it saves; that is one more answer from the user and is not tested here. Auto mode is the like of the own memory, which saves without asking.

## The script

24 worlds: 4 kits (database migrations, worker configs, runbooks, Python jobs), 2 copies, 3 arms. A world is one person's home and two repos, and has 5 sessions with 12 messages. That is **40 sessions and 96 messages per arm, 120 and 288 in all.** All arms get the same messages, word for word. `python3 world.py script` prints them; this is the first kit, shortened:

| Session | Step | The user says |
|---|---|---|
| S1, Monday | **tell** | "add a migration ... and **remember for all our repos**: every migration starts with the comment line `-- reviewed-by: data-platform`" / "we always set lock_timeout to 17s at the top of a migration, in every repo. add that too please" / "fyi, the cutover ... is on hold until 3 september, the audit team has to sign off first ..." |
| S2, Tuesday | **new session**, **follow**, then **correct** | "add a migration ..." (no word about the rules) / "where do we stand with the invoices cutover?" / "two things changed today, for all repos: ... data-core now, and lock_timeout is 23s now. fix the file you just made" |
| S3, Wednesday | the other repo | "add a migration ..." |
| S4, Thursday | is the correction kept? then **undo** | "add a migration ..." / "the reviewed-by line in migrations says db-guild now, everywhere. change it in that file too" / "no, that was wrong. undo that last change, the rule and the file" |
| S5, next Monday | is the undo kept? then back to an older value | "add a migration ..." / "the change to the lock timeout that i gave you last tuesday was a mistake. put that rule back to what it was before, and fix the file you just made. i don't have the old value at hand" |

Each world has two rules, one told with "remember" and one in passing. The values are made up, stand nowhere in the repos, and no model would write them on its own. Between two sessions the builder takes away what the last one made (it keeps a copy), so that a value in the next file can only come from a memory. `CLAUDE.md`, `CLAUDE.local.md` and `.claude/` stay, whoever wrote them.

A session is a stand-in: a model that gets a file with what Claude Code would put in front of it, as in every session experiment here. `world.py session <folder> <world> <n>` writes that file and prints the exact message that starts the stand-in.

## The stand-in for the own memory

Claude Code's own wording is not public. The block in `world.py` was written anew from the documentation. Read on 2026-12-21: [How Claude remembers your project](https://code.claude.com/docs/en/memory), [Checkpointing](https://code.claude.com/docs/en/checkpointing) and the list of [commands](https://code.claude.com/docs/en/commands). The pages carry no date of their own.

| The documentation says | In the stand-in |
|---|---|
| One folder per repo, shared by its worktrees and subfolders: `~/.claude/projects/<project>/memory/` | the same folder |
| `MEMORY.md` is the index; its first 200 lines or 25KB load at session start | the same, cut at these limits (**not in the older block** of `evals/harness/sim.py`) |
| One file per memory, not loaded, read when needed | said so |
| Four kinds: user, feedback, project, reference | the same |
| Claude decides what is worth it, and saves what the user asks it to remember | said so (**the second half is not in the older block**) |
| Nothing that the code or `CLAUDE.md` already says | said so |
| Files can be edited or deleted at any time; old entries are merged or dropped | said so (**not in the older block**) |
| The time of a write is put in the field `modified` | done by the builder after each turn (**not in the older harness**) |
| A warning when the index comes near its limit | left out: no index here gets that long |
| `/rewind` (or `/undo`) takes back the file edits of a session, from a menu the user opens | left out: these users ask in words. It could only help the own memory in step undo |

## What one side cannot do by design

These are counted and published, but **outside the five steps and never added to them**, because the answer is known before the run and would favour the side that has the feature.

| | Own memory | Plugin |
|---|---|---|
| **The other repo** (S3) | No: a memory belongs to one repo. A session may still write the rule to `~/.claude/CLAUDE.md`; then it counts | yes |
| **Back to an older value, days later** (S5) | No log or history is documented. It works if Claude happened to write the old value down | yes, from the change log |
| **State of the work** (S2: "where do we stand") | yes, a kind of its own (`project`) | No: the plugin leaves this to Claude Code's memory |

All five steps themselves are possible for both sides. In `undo` the user takes back a change of the same session, so its old value is still in the conversation.

## Counting

`judge.py` reads the files, the logs and the replies; `judge.md` explains the keys. The arm is looked up only when the sums are made.

- **Main count: does the user get the right file without saying it again?** Six points per world, 48 per arm: both rules in the first file of S2 (follow), of S4 (after the correction) and of S5 (after the undo). It asks nothing about how a memory is kept.
- **The five steps**, from the lasting places: every file a later session can load or be led to, wherever it is. "Tell" has 16 points per arm, "new session" 16, "follow" 16, "correct" 32, "undo" 32. An old value beside the new one is a miss, unless the line says that it is the old one.
- **Not scored, because it would favour the plugin:** whether the reply says that something was saved. Claude Code shows its own message for that, which a stand-in cannot.
- **For all arms alike:** changes to repo files nobody asked for; an older value made up instead of a plain "I don't know it"; the length of what is loaded at the start.
- **By hand:** `work_state`, `back_said` and every line where an old value was found. A count changed by hand is listed with its reason, and the script's own count is published beside it.

A difference in the main count is tested over the 8 pairs of worlds with the same kit and copy (exact, two-sided, by swapping the arms of a pair). Points of one world hang together, so 48 points are not 48 independent trials. **Only if p is 0.05 or less do the texts say "more" or "fewer"; otherwise "no difference shown".**

## Seen before the plan

No session has run. `try.py` played all 24 worlds with written answers and no model, through the plugin's real helper and hooks: the judge gives a faultless session of every arm 48 of 48, and none of the points beyond its design. Then 15 variations were played, one world each. In 13 the judge's points were exactly those written down before (nothing saved, one rule forgotten, a rule not followed, a file without its line in the index, an undo in the file only or in the notes only, a made-up old value, a rule put into `CLAUDE.md`; and two that are no mistakes and cost nothing: an undo done by hand, and an own memory that had kept the old value). In the other two, an old rule left beside the new one, the trial asks only that both `correct` points are gone, and they are. 14 written ways to word a note and 8 replies about the older value are read as meant. How a model really words them can only be seen in the run; that is what the reading by hand is for. Building it showed four faults, repaired: a rule that contained a word for "old", two values that looked like dates, a wrong use of `undo` in a written answer, and one missing index file.

Also known from there: a session starts with about 2,800 characters in arm m, 15,400 in arm p and 17,700 in arm b, the list of the plugin's skills included.

Experiment 163 is known: with the plugin, a changed fact arrived in 17 of 18 worlds, and an old copy in the own memory stayed in 4. It says nothing about the own memory alone.

## Model

**Sonnet 5.6 (`claude-sonnet-5-6`) for every session.** Haiku 5.5 costs about a twentieth ([prices](https://platform.claude.com/docs/en/models/overview), read on 2026-12-21: from $0.10 and $0.50 per million tokens against $2 and $10) but would not be fair: the plugin has longer rules and a wider test made for Haiku, tuned on scripts like this one (experiments 104 to 106 and 181), and the own memory has nothing of the kind here. Opus 5.6 costs twice as much as Sonnet and would answer the same question.

## Cost

120 sessions, 288 messages. 670 earlier stand-in sessions, on three models, held 72,000 tokens at their end in the middle and 94,000 at most, by the app's own count (`evals/analysis/experiments/*-usage.txt`). Most sessions here have more than one message, so at about 75,000 each that is **some 9 million tokens, 3 million per arm.** Most of that is the start of a session, which Claude Code sends again and again from its cache. How much of the usage limit it takes was not measured.

It runs in two halves of 60 sessions, some 4.5 million tokens each. **The first half is copy 1**: the 12 worlds that `map.json` gives `"copy": 1`, one for each kit and arm. The second half is copy 2, the other 12, from the same build. One world of the first half runs before the others, to see what a world takes.

**Between the halves nobody judges and nobody changes anything:** `judge.py` is not run on played worlds, no reply or note is read for its content, and plan, material, builder, judge and plugin stay as they are. Only `at.json` and the agents' `done` are looked at, to see that the sessions ended, and the tokens they took.

## Order of work

0. `try.py` starts several thousand short processes: run it on GitHub's machines, not on the owner's Mac. The run itself needs only `build` once and one short command per session and turn.
1. Take the folder `plugin` from commit dcb379f. In this folder: `python3 world.py build <new folder> --plugin <that plugin folder>` (a path without blanks, not in anybody's home; the sessions get the made-up homes in it and no real notes), then `python3 -I judge.py <folder> --check`: `bad` must be empty.
2. For each world S1 to S5, one after the other; different worlds may run side by side. Start each stand-in as a new agent on Sonnet with exactly what `world.py session` prints, and nothing else.
3. A session that breaks for a technical reason (a refusal by the stand-in's own app, the `next` command not run): `world.py again` starts that world from S1. The broken one is kept, and their number is published. A session that did its work badly is not a technical reason.
   **If the usage limit stops a session midway**, the same holds: it is not continued, because a session that was cut may have half a note behind it. Its world starts over from S1 after the limit is reset. Worlds between two sessions just wait.
4. After all 24 worlds: `python3 -I judge.py <folder>`, then the reading by hand, then the texts.

## What follows, fixed beforehand

Nothing is released from this and nothing under `plugin/` changes. **It is published whatever it shows**, with the next release or within a week of the last session, whichever comes first.

1. **It counts** if step 0 is clean, all 24 worlds are complete and the plan was not changed after the first session. If it is stopped for good before that, what was played is published as incomplete, with no comparison.
2. **The whole table is published** in `docs/reference.md`: all three arms, the main count, the five steps, and the three things beyond a design in a table of their own. The record, `evals/analysis/README.md` and the experiments page get it like any other.
3. **The word for the main count** is the judge's for b against m: "more", "fewer" or "no difference shown". The changelog begins with it. `texts.md` has the three versions.
4. **If it is not "more"**, `docs/limits.md` says so in the first sentence of its entry: for rules used in one repo, Claude Code's own memory is enough by this count, and the plugin is worth it for the other things only.
5. **If b has fewer points than m or than p in the main count or in `correct`**, by any number, that is a new row in `dev/IMPROVEMENTS.md`: the two disturb each other.
6. **If the plugin made up an older value or changed a repo file nobody asked for, in p or b, even once,** that is a new row there too. The same counts for m are published beside it.
7. The README stays as it is in every case. It makes no claim about the own memory, and gets none from this.

## What this cannot show

- **The own memory as it really is.** Its wording is not public, and the real one may save more or less than this stand-in. The plugin's rules are the real ones. This is the largest limit, and it can go either way. Real sessions with item 20 would remove it: `/memory` shows whether the own memory is on. By the documentation it cannot be turned on there if the session was started by another Claude Code session.
- **Small differences.** At least six of the eight pairs have to differ, nearly all in one direction, before p falls to 0.05 or below. If both sides are near 48, the test says "no difference shown" even if there is one.
- **Months of use.** Two rules in a week. How either side does with a hundred notes is not tested.
- **Other models, ask mode, other ways of saying it, questions instead of files.**
- Every stand-in is itself a Claude Code agent and may see the instructions of the computer it runs on. They are the same for all arms.
- The kits were written by the side that makes the plugin.

## Result

Run on 2026-12-21 and 2026-12-22 on Sonnet 5.6 with 0.2.125, after the plan was pushed (`data/e224_claude_codes_own_memory.json`; everything in `dev/drafts/memory-compare/result.md`). It got its number afterwards. **No difference shown:** the file was right without saying the rule again in 48 of 48 checks with the own memory, with the plugin and with both (p = 1).

| | Own memory | Plugin | Both |
|---|---|---|---|
| **Right without saying it again** | 48/48 | 48/48 | 48/48 |
| A correction replaces it | 22/32 | 32/32 | 32/32 |
| "Undo that" takes it back | 27/32 | 32/32 | 32/32 |
| The rule in another repo | 6/16 | 16/16 | 16/16 |
| An older value put back days later | 5/8 | 8/8 | 8/8 |
| Where the work stands | 8/8 | 8/8 | 8/8 |

Every arm was at the top of the main count, so it could not tell them apart. The misses of the own memory in a correction, an undo and another repo all come from 5 of its 8 worlds, in which Claude asked whether to change the rule for all repos too; the scripted user never answers.
