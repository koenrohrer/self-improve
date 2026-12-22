# Experiment NNN (draft): the right note is found by meaning

Draft for item 7. To be numbered, committed and pushed with the variant patch and the probe before the counted run.

## Question

A request often says what it needs in other words than the note does. When Claude gives related words with each note it saves, does the prompt hook name the right topic for such requests, without naming wrong ones more often?

## Arms

- **r:** the released version. It names a topic whose name, or two of whose own key words, stand in the request.
- **v:** the variant patch. `si.sh note` takes `--alone` (words that mean this topic only) and `--with` (words that fit it and other work too). They are kept in `~/.claude/self-improve/related.txt`, never in the note. A telling word counts two, a supporting one and the note's own words one each; three within one note name its topic, and only the topic that fits best is named.

## Seen before the plan

On the first set (`dev/meaning/README.md`): r found 1 of 100. A first version of v was frozen and then missed its own criteria on the held half (63% found with Sonnet's words, 75% with Opus's, more ordinary requests naming a note). This version was chosen on all of that set, so this is a **second attempt**. There it found 66 (Sonnet's words) and 70 (Opus's) of 100;
ordinary requests that named a note went from 9 to 20 and 15 of 100; requests that share words with their note from 40 to 52 and 50 of 60. **Expect it to be close or to fail**, on the wrong notes most of all.
An ordinary request took 3.1 ms longer than with r on Ubuntu, 3.1 to 3.6 on Windows, 4.0 and 4.6 on the user's Mac and 4.7 and 5.3 on GitHub's Mac, where one took more than 100 ms in all (300 calls each, 120 notes that are not loaded). So the time is close to its limit as well. No ordinary text got longer.

## Material

`dev/drafts/meaning/`: 30 new topics with 120 notes, 100 requests that share no word with their note, 100 ordinary requests, 60 that do share words. The rule was committed (`f4cd981`) before the requests were written; the later commits change how the index is read (time) and the name of the file the words are in, and the counts on the first set stayed the same to the last one. Each file is by a fresh agent that saw the notes and its own instruction only; the related words are by agents that saw the notes and the text of the
skill `capture-knowledge`, never a request. The session that built the feature has checked the form of the files by script, has read none of the requests or words and has scored nothing. Whoever runs the experiment should not read them before the plan is pushed, and changes nothing in them.

## Counting

`meaning-probe.py R V`, once each on Windows Server 2025, Ubuntu 26.04, macOS 15 and the user's Mac (the counts have no chance in them and must be the same on all; the time is not). It starts no session. For r, for v without any words, and for v with the words of each writer:
1. **found:** of the 100 requests, those for which the needed topic is named;
2. **wrong:** every topic named that is not the needed one, over all 260 requests; `ordinary` is the part of the 100 requests that need nothing;
3. **same:** of the 60 requests that share words, those for which the needed topic is named;
4. **time:** 300 ordinary requests with r and with v in turn, and how many of them that name no topic got a longer text.

## What follows, fixed beforehand

**Released** if all of these hold, with the words of Sonnet and with those of Opus, each by itself:
1. found is at least 70;
2. wrong is not higher than with r, and `ordinary` is not higher than with r;
3. same is not lower than with r;
4. an ordinary request takes at most 5 ms longer than with r (median of the differences) on Ubuntu, GitHub's Mac and the user's Mac, and none that names no topic gets a longer text. On Windows the time is reported;
5. v without any words finds what r finds or more among the 60, so nobody who updates loses anything before their notes have words;
6. every script check passes on all systems, `dev/test_meaning.py` among them.

If only 2 fails, that is not a pass with a remark: the yardstick of item 7 names it. The result then says how many wrong lines were bought with how many found notes, and the owner can decide whether the trade is wanted.

## What this cannot show

- Whether a session gives such words when it saves in the middle of other work. The writers had nothing else to do. This needs sessions, and is the next question if this one passes.
- Small models: Haiku's words found 9 of 49 on the first set. `words-haiku.json` is scored and reported, and decides nothing.
- Whether Claude finds the topic without the hook: a session sees the index of topic names and may pick by meaning itself. Only the hook is counted here.
- Real requests. All of these were written by models that knew the notes.
