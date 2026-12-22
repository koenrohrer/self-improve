# Handover: notes found by meaning (item 7)

Branch `side/find-by-meaning`, base `e550c74`. Suggested lines; numbers in angle brackets come from the counted run. **The yardstick is not reached so far**, see the first section. Nothing here should be released on the numbers of the first set.

## Where it stands

| First set, real hook | found of 100 | same of 60 | ordinary requests that name a note, of 100 | wrong names in all 260 requests |
|---|---|---|---|---|
| released rule | 1 | 40 | 9 | 20 |
| variant, Sonnet's words | 66 | 52 | 20 | 36 |
| variant, Opus's words | 70 | 50 | 15 | 20 |

- These numbers are **fitted**: the rule was chosen on this set after the first version missed its criteria on the held half (`dev/meaning/README.md`). The second set is unscored.
- "At least 70" is just met with Opus's words and missed with Sonnet's. "Wrong notes do not rise" is met for neither when ordinary requests are looked at alone. A wrong name costs one sentence in the prompt and at most one needless read.
- About half of the wrong names on ordinary requests come from the topic's own name used in another sense (an airflow in a PC case). The released rule makes the same ones.
- Compared on the half for tuning, before the related words were chosen (found of 49; ordinary of 50 that name a note): word stems on today's words 0; stems on all words of the notes 3 with 12; a general word list shipped with the plugin 3 to 7 with 3 to 12, or 14 with 37; related words given at save time 33 to 36 with 4 to 6. A list cannot know what a company calls its things.
- An ordinary request takes 3 to 5 ms longer with 120 notes that are not loaded (the plan has the figures per system), 0.2 to 0.7 ms with notes that have no words. The limit is 5: GitHub's slow Mac was at 4.7 and 5.3. No text got longer.
- Haiku's words found 9 of 49. The gain depends on the model that saves.

## What changed

- `si.sh note` takes `--alone` and `--with`; `lib/layers.sh` keeps the words (`related_add`, `related_notes`) and an index for the hook; `si.sh related` lists the notes without words; `related_fit` in `si.sh` is the lookup; the block in `lib/prompt.sh` picks the best topic.
- The skills `capture-knowledge` and `notes-cleanup` say how to choose the words. About 310 characters of words per saved note, so every save costs Claude that much more writing.
- `dev/test_meaning.py` (27 checks; 13 fail on the released plugin) runs in the workflow on all systems.

## Merging with `side/track-record`

Both change the block "Notes that are not loaded" in `lib/prompt.sh`. There, `topic_hit` answers yes or no at two words and every hit is named. This branch needs the number of words, because the best topic wins and a topic with related words needs three of its own. Suggested: let `topic_hit` leave its count in `khits` (99 for the topic's name) and return as now; the loop over topics that are not loaded
keeps this branch's five lines after it, the track record goes on using the answer. `came` must then get `knames`, the topics really named, after the loop. `prompt.sh` is at 593 of the 600 lines the checks allow, so something has to move out when both are in.

## README, "Where it is weak"

Only if the experiment passes; replace the sentence "With many topics, a note that is not loaded is easily missed when your request names neither the tool nor the subject; pinning the topic fixes that." by:

> With many topics, a note that is not loaded can be missed when your request names neither the tool nor the subject: in a test with 100 such requests, <n> to <n> of them brought up the right note (1 before), and <n> of 100 ordinary requests brought up one they did not need. Pinning the topic always works.

## docs/limits.md, "Many topics", at the end

> Since <version> Claude keeps other words beside each note it saves, and a request that uses those finds the note too: <n> of 100 requests that shared no word with their note with words chosen by Opus, <n> with Sonnet's, 1 before (experiment <n>, script only, no sessions). With Haiku's words it was far fewer. Notes from before have no such words until the notes check has added them, 40 at a time. Whether a session chooses words as good as the test's while it is busy with other work has not been measured.

## docs/reference.md, table of files, after `told.cache`

> | `~/.claude/self-improve/related.txt` | Other words for your notes, one line per note: what a request may say that needs the note and does not use its words. Chosen by Claude when it saves, never shown in the note, checked for secrets like the note. A line goes when its note goes. Safe to delete; the notes check fills it again. |

## CHANGELOG

> A note that is not loaded is found when you say it in other words.
>
> - **Before,** a request brought up such a note only when it used the topic's name or two of its key words. Of 100 requests that share no word with the note they need, <1> did.
> - **Now** Claude gives each note it saves a few other words for the same thing, and requests are compared with those too: <n> of 100 with Opus's words, <n> with Sonnet's.
> - **Only the topic that fits best is named,** two when they fit equally well; it used to be up to two in any order.
> - **The cost.** <n> of 100 ordinary requests bring up a note they do not need (<9> before). A save takes about 310 characters more. An ordinary request takes <n> ms longer.
> - **Your older notes** get their words in the next notes check, 40 at a time.
> - **Not covered.** No session was run. Words chosen by Haiku help little.

## dev/IMPROVEMENTS.md, item 7

If the experiment has not run yet: state **built, not proven**; "first version missed on the held half (63% and 75% found, wrong notes up); second version waits on `side/find-by-meaning` with an unseen set for experiment <n>".

## Seen on the way, not touched

**The released prompt hook gets slower with every request it has seen.** For each new request it compares the words with every line of `seen.log`. With 260 different requests, each in a session of its own, the median went from 44 to 190 ms on Ubuntu, 86 to 299 on GitHub's Mac and 116 to 295 on Windows; after 520 it was 414, 670 and 569 (no session start in between, which may shorten the file). The file may hold 300 lines, so somebody who uses the plugin daily is likely to pay much of this on each such request. Far more than the 5 ms this item was held to.

## For the experiment

Plan `meaning-plan.md`, probe `meaning-probe.py`, material `meaning/`. The patch: `git diff e550c74 side/find-by-meaning -- plugin`. Do not read the requests before the plan is pushed. The file count in `CHANGELOG.md` is checked by `dev/test_docs.py`, so `docs` fails on this branch until the release writes the new count; it fails for no other reason.
