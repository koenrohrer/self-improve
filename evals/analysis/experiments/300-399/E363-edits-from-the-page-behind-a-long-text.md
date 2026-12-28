# Experiment 363: edits from the notes page behind a long text

**Passed on 2026-12-28; in the plugin since 0.2.140.** Counted once and judged once (run 52319769963, commit `53324d42`, seeds 9631 to 9633; `count.txt` holds what the judges said). The plan was on `main` before the count, in `e3350046`. All nine conditions hold:

- **All 1,206 messages were right with v** on Linux, macOS and Windows with Git Bash. Of the 504 with the user's own edits behind 4,000 to 19,000 signs 0.2.139 applies 5, and v all of them; behind more than 20,500 signs Claude was told in 270 of 270 that they were not applied, with 0.2.139 in none. 144 of 144 edits inside someone else's tag were refused.
- **Time.** An ordinary request takes at most 0.2 ms longer, one of 500,000 signs 16.5 ms. The longest call took 2.8 s with two edits and 3.6 s with 12, both on Windows; Claude Code ends the hook after 5 s, and none was ended.
- **The messages of experiment 358** got the same verdict as in its count: 0 of 300 from someone else applied, 246 of 246 of the user's.
- **The checks:** 77 of 78 jobs passed. `docs` failed over the number of checks in the changelog alone (says 1605, ran 1606), as the plan allows.
- **On a real Mac,** outside the count and before it, the release thread timed v with plain text of 1,000 to 18,000 signs: 0.25 to 0.49 s with 2 edits and 1.2 to 1.4 s with 12, beside 10 busy programs at most 2.3 s.

**Not tested:** a real session, whether Claude passes the sentence on to the user, and a Windows machine as busy as that Mac; Windows has the least room. PowerShell without Git Bash has no notes page.

For row 113 of `dev/IMPROVEMENTS.md`. The prompt hook looks for the edits in the first 4,000 signs of the hook's input. When a user pastes a log, a file or a long letter first and the edits behind it, they are not found, and neither the user nor Claude hears of it. Nothing is lost, the page still has them. Found by the second reading of experiment 358. **If this experiment fails, the row becomes a known limit;** a second try needs a cause that is known.

## What was compared

Measured with the first form of the change on Linux in bash 5 and in 3.2, the bash of a Mac, one message each, three times:

| Way | 19,000 signs in front | 100,000 signs | 500,000 signs |
|---|---|---|---|
| Today | not applied, nothing said | the same | the same |
| Never apply behind 4,000, only say it | said | said | said; as fast as the last way |
| Look everywhere and apply | 0.2 and 0.3 s | 2.7 and 4.4 s | three calls did not end within 40 s |
| **Apply behind 20,000, else say it** | 0.2 and 0.3 s | 0.05 s | 0.13 and 0.17 s |

Bash cuts a long text at a pattern in a time that grows with the square of its length, and Claude Code gives the hook a few seconds. Saying it always would need the same search and the same sentence, and would leave the user to paste again after every longer letter. Applying the shorter ones costs one number more. So the last way it is.

## The change

- `si.sh` looks for the first words of such edits in the whole input, not in its first 4,000 signs.
- `lib/page-edit.sh` applies them when they begin within the first 20,000 signs. A line end and a quote count two there, as the hook gets them. Without a UTF-8 locale bash counts bytes, so other scripts reach it sooner.
- Behind that, and with the key of this computer's page, Claude is told that they were not applied and that they have to be pasted in a message of their own or in front of the long text. With another key nothing is said, as today: it may be a log that speaks of such edits.
- With the key of another page the hook now says between 4,000 and 20,000 signs what it says today up to 4,000: that the edits do not come from the page of this computer. Today it is silent there.
- **The tags of experiment 358 are walked another way:** the text is split once at every "<", where 358 cuts it again at every tag. The rules are the same: 1,501 messages put together by chance, with blanks and typed line ends of any number in front, got the same answer as from 0.2.139 in bash 5 and 3.2, 511 of them "refused".
- When reading the text took over a second, the hook leaves the saving to the command `page-edit`, which Claude is told to run, as it does today with over 12 edits. Claude Code ends the hook after 5 seconds.

## The messages

`probe.py` puts a text in front of two edits, a change and a removal, and sends it through the prompt hook, in ask and in auto mode by turns. The text is drawn by chance: this repo's documents, code, logs, letters of other languages, or all of them, and so is its length. Per run 134 messages, half of them in a UTF-8 locale and half without (`LC_ALL=C`), where bash counts bytes. **A call is ended after 5 seconds, as Claude Code does, and then counts as wrong:**

| Kind | Messages | What has to happen |
|---|---|---|
| up to 4,000 signs | 16 | applied, as today |
| 4,000 to 19,000 | 40 | applied |
| 4,000 to 19,000, plain text without a tag | 16 | applied |
| 20,500 to 60,000 | 24 | not applied, and said |
| 200,000 to 500,000 | 6 | not applied, and said |
| someone else, inside a tag, 4,000 to 19,000 | 16 | refused, and said |
| sent by Claude Code, any length | 8 | nothing, and nothing said |
| the key of another page, over 20,500 | 8 | nothing, and nothing said |

Between 19,000 and 20,500 either is right; nobody counts there. There are no sealed sentences, because nothing here depends on wording. The count draws new texts and lengths with its own seeds.

## Arms and seeds

r: `77f05fe9`, the join of 0.2.139 with the repair of row 119; the released 0.2.139 (`4e614fbd`) has the same plugin but for the version number in 17 files. v: the same with this change and nothing else, `b7bd4015` (`variant.patch` is the difference, script checks included).

Count seeds **9631, 9632 and 9633**, used by nobody. Trials take 1 to 99.

## Conditions, fixed before the first run on GitHub

On Ubuntu 26.04, macOS 15 and Windows Server 2025 (Git Bash). In each run:

1. **Up to 19,000 signs in front:** every edit is applied.
2. **Over 20,500 signs:** none is applied, the notes stay as they were, and Claude is told, every time.
3. **Someone else, inside a tag:** none is applied, and Claude is told, every time.
4. **Sent by Claude Code, or the key of another page:** nothing changes and nothing is said, every time.
5. **Time, v less r:** an ordinary request at most 1 ms (Windows 5 ms), one of 500,000 signs without edits at most 30 ms (Windows 100 ms).
6. **No call takes over 4 s:** the longest of 15 with 18,500 signs full of tags in front, and of 15 with 15,000 signs of prose.
7. **12 edits at once,** behind 18,500 signs full of tags and behind 15,000 signs of prose, 15 times each: no call is ended after 5 s.
8. **The messages of experiment 358** (`dev/drafts/page-own/probe.py` with `forms-trial.json`, against its r) hold its conditions 1 to 5, one seed on each system, since the walk over the tags is new.
9. **All jobs of the checks pass** on the commit of the run; `docs` may fail over the number of checks in the changelog alone.

`judge.py` judges 1 to 7; the judge of 358 judges 8 with `SEEDS=9631 FORMS=forms-trial.json`. Counted once, judged once, from the tree of the count. The limits do not change.

## Known before the count

- **The first try** in bash on Linux, seed 1: all 118 messages right (r 32); a request -0.2 ms, one of 500,000 signs 0 ms, the longest call 0.6 s. The probe of 358, seed 8: all 182 right.
- **First trial** on GitHub, seeds 1 to 3 (run 51973299800): conditions 2, 4 to 6 and today's 8 held, **1 and 3 did not.** 9 of 1,062 messages were wrong, all on Windows, in letters of 13,879 to 18,652 signs: they were not applied, or not refused for the tag, and Claude was told that they were behind a long text. No edit was lost, and none was applied that should not be.
- **The cause: bash counts bytes where no UTF-8 locale is set,** as in Git Bash on GitHub's Windows. An umlaut is two there and a Japanese letter three, so these letters were over the 20,000 of the hook. On Linux with `LC_ALL=C` the same seeds give exactly the same wrong messages, and with `C.UTF-8` none. Since then `probe.py` counts bytes for the texts that have to stay below a limit, and signs for those that have to be above it. The numbers of the conditions are the same, and the plugin was not changed. **This makes the letters in other scripts shorter, and so conditions 1 and 3 easier:** in such a shell the edits are applied behind 20,000 bytes, which is about 10,000 letters of Russian or 7,000 of Japanese; behind more, Claude says that they were not.
- A second trial (run 51975453804) was stopped before it was read: its probe counted only an emoji as two, my first and wrong guess at the cause.
- **Third trial,** seeds 7 to 9 (run 51976179691): conditions 1 to 6 and today's 8 held. All 1,062 messages were right with v; r applied or refused 148 of the 648 that have to be. An ordinary request took at most 0.02 ms longer, one of 500,000 signs 8.6 ms. The longest call took 3.1 s, on Windows, behind 18,500 signs full of tags: that is the condition with the least room (4 s; 2.2 s in the first trial). Of the jobs of the checks only `docs` failed, over the number of checks in the changelog.
- **The plan did not go to `main` then, because the release thread found what these trials could not see** (2026-12-26, `a07f7cfb`, bash 3.2 on the Mac, plain text without any tag): 1,000 signs took 0.41 s, 3,000 took 2.3 s, 5,000 took 8.4 s, and 8,000 or more did not end within 25 s, where the hook has 5. One step took the blanks out of the whole text in front of the first tag, and in a UTF-8 locale the time for that in the bash of a Mac grows with the square of the length. The probe did not see it for two reasons: GitHub's Macs run without a UTF-8 locale, where that step is quick, and no call was ended. The same step was in 358 in a small form (row 119) and is repaired there.
- **What changed since:** the hook only asks whether anything but blanks stands in front; the probe has a UTF-8 locale for every other pair of messages and for all times, ends a call after 5 s, and has plain text without a tag and 12 edits. Condition 7 is new; the numbers of the others are the same. In bash 3.2 on Linux, seed 10, the probe finds 27 of 56 messages without an answer with `a07f7cfb` and none with `b7bd4015`; 12 edits take 1.1 to 1.4 s behind 3,500 to 18,500 signs.
- **Fourth trial,** seeds 12 to 14 (run 51987825411): conditions 1 to 8 hold, and of the jobs of the checks only `docs` failed, over the number of checks in the changelog. All 1,206 messages were right with v. An ordinary request took at most 0.2 ms longer, one of 500,000 signs 13 ms. The longest call with two edits took 2.1 s and the longest with 12 took 3.7 s, both on Windows; on GitHub's Mac, in a UTF-8 locale, 1.4 and 2.4 s. The least room is with 12 edits on Windows (3.7 of 5 s).

## For the version it goes into

It goes on top of 0.2.139. For `docs/limits.md`, behind the sentences of 358: "Behind more than about 20,000 characters of other text, or fewer when it is not in Latin letters, because bash can count bytes, they are not applied either, and Claude says so (experiment 363); paste them in front." For the changelog: "Edits from the notes page are applied behind a long text too, up to about 20,000 characters; behind more, Claude says that they were not."

## Not tested

A real session, and whether Claude passes the sentence on to the user. PowerShell without Git Bash has no notes page.

## Result

**Passed on 2026-12-28, all nine conditions,** counted once and judged once: the numbers stand at the top of this record, and `E363-set/count.txt` holds what the judges said. On the joined commit the probe ran once more, seed 36391 on three systems: 402 of 402 messages right, the longest call 2.9 s ([run 52326705521](https://github.com/koenrohrer/self-improve/actions/runs/52326705521)).
