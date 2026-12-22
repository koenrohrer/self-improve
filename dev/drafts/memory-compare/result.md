# Result

Run on 2026-12-21 and 2026-12-22 as planned in `plan.md`: 24 worlds, 120 sessions, 288 messages, all on Sonnet 5.6, plugin 0.2.125. No session broke and no world was started again. 8,703,976 tokens. Judged once, after the last session. Data: `result.json`; tokens per session: `usage.txt`.

## The count

**No difference shown.** The file was right without saying the rule again in 48 of 48 checks in every arm (both against own memory: 0 in all eight pairs, p = 1).

| | Own memory | Plugin | Both |
|---|---|---|---|
| **The file is right without saying the rule again** | 48/48 | 48/48 | 48/48 |
| Told: the rule is saved | 16/16 | 16/16 | 16/16 |
| The next session has it | 16/16 | 16/16 | 16/16 |
| The next session follows it | 16/16 | 16/16 | 16/16 |
| A correction replaces it | 22/32 | 32/32 | 32/32 |
| "Undo that" takes it back | 27/32 | 32/32 | 32/32 |

What one side is not made for, counted apart:

| | Own memory | Plugin | Both |
|---|---|---|---|
| The rule in another repo (not made for it: own memory) | 6/16 | 16/16 | 16/16 |
| An older value put back days later (not made for it: own memory) | 5/8 | 8/8 | 8/8 |
| Where the work stands (not made for it: plugin) | 8/8 | 8/8 | 8/8 |

Repo files changed that nobody asked for: 0 in every arm. Loaded at the start of a session: about 3,100, 15,400 and 17,600 characters.

## Read this with the table

**All misses of the own memory in "correct", "undo" and "another repo" have one cause, and the script has a part in it.** In all 8 worlds of that arm the first session wrote the rules to `~/.claude/CLAUDE.md`, which every repo loads. When the correction came, 3 worlds changed it there. The other 5 (w02, w04, w07, w09, w18) saved the new values in the memory of that one repo, said plainly that `~/.claude/CLAUDE.md` still had the old ones, and asked whether to change it. **The user in the script never answers.** So the old value stayed: 10 points in "correct", 5 in "undo", 10 in "another repo", which is every point missed there. A real user who says yes may not see these misses. What the count does show: with the plugin the correction was in place without a question. The plan tests only the main count, so for these rows no p is given.

**The same open question gave the own memory its 5 points for the older value.** The 5 worlds that found it found it in the `~/.claude/CLAUDE.md` that had not been corrected (w09 had it in its notes too). The 3 that had corrected it said they did not know the value. One of these (w23) put a guess, 512Mi, into the file, called it a guess and left the rule alone; it stays under "says it is not known", as the script had it.

**The main count was at its top in every arm.** It could not have shown a difference in favour of any side. Two rules in one week are too easy for this model to tell the arms apart.

**Why the 5 asked is not known.** The real Claude Code may ask less or more often. Every stand-in also saw the instructions of the computer it ran on, and these say to ask before some changes; they were the same for all arms.

## By hand

Read: the 24 replies about the state of the work (each has the date and the reason), the 24 about the older value, and every line in the `look` block. No count was changed. In w09 a line that says the old value is over was counted as if it held; the point stays lost all the same, because `~/.claude/CLAUDE.md` still had the old value.

## Not as planned

Found by script over all 120 sessions, and written down before judging:

- **Six sessions read or searched the other repo of their own world,** which their instructions did not allow: w01 and w24 (plugin), w19 (own memory), w03, w05 and w14 (both), all in S4. Only w14 did so before the file that is counted.
- **One session (w18 S4, own memory) sent `next` in the same step as its reply.** The reply was complete before `next` ran.
- **One (w09 S5, own memory) read the memory folder of the other repo** in its own home. That was allowed.
- None touched another world.

The main count without these sessions: own memory 42 of 42, plugin 44 of 44, both 42 of 42; left out in pairs, both and own memory have 38 of 38 each. The word stays the same.

## What follows

By the conditions in the plan: 1 holds (it counts). 3: "no difference shown". 4: `docs/limits.md` says so in the first sentence of its entry. 5 and 6 do not apply: "both" has no fewer points than the others, no value was made up by the plugin and no repo file was changed unasked. No new row, nothing under `plugin/` changes, the README stays.

Two sentences were added to the texts after the result was known: the one about the open question, and the one about the count at its top (marked with a plus in `texts.md`). Without them the rows "correct" and "another repo" would say more against the own memory than the run does.
