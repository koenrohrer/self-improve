# Experiment 245: a note is found when you say it in other words

Written and committed, with the variant patch and the probe, before the counted run. Item 7 of `dev/IMPROVEMENTS.md`: "of 100 requests that share no word with the note they need, at least 70 bring it up, and wrong notes do not rise".

## Question

A request often says what it needs in other words than the note does. When Claude gives a few such words with each note it saves, does the prompt hook name the right topic for these requests, and does it leave ordinary requests alone at least as often as before? Both count the same. And if the whole aim is out of reach, does a stricter version find a part of them without one wrong note more?

## Arms

- **r:** 0.2.131 with the changes of experiments 234, 235, 236 and 239 to 244. It names a topic that is not loaded when the request holds its name or two of its key words, and at most two topics.
- **s, the variant:** `E245-variant.patch`. `si.sh note` takes `--alone` (words that mean this topic only) and `--with` (words that fit it and other work too), kept in `~/.claude/self-improve/related.txt`, never in the note. A telling word counts two, a supporting one and the note's own words one; four within one note name its topic. Where every note of a topic has such words, the topic's bare name needs two more of its words beside it. Only the topic that fits best is named, two when they fit equally well. The search is a part of its own, `lib/related.sh`. The topics it names are the ones the track record (experiment 234) counts as asked for. On Windows without Git Bash the two options are taken and nothing is done with them.
- **v, the fuller one:** s with `E245-fuller.patch`. Three points within one note are enough, and where all notes of a topic have such words three key words name it instead of two.

In the drafts v was the variant and s came second. Because v is expected to miss its goal, s is what stands on the other changes and gets the script checks; the conditions of both are the ones of the drafts, and nothing of them was changed.

## Seen before the plan

This is the **third version**, chosen on the first set (`dev/meaning/README.md`), which therefore proves nothing. The first version was frozen and then missed its own conditions on the untouched half of that set. On all of it, counted by the hook itself:

| of | found (100) | ordinary requests that bring up a note (100) | wrong names in all 260 | found among those that share words (60) |
|---|---|---|---|---|
| r | 1 | 9 | 20 | 40 |
| v without words | 1 | 9 | 19 | 40 |
| v, words by Opus | 70 | 8 | 14 | 47 |
| v, words by Sonnet | 67 | 16 | 31 | 52 |
| s, words by Opus | 48 | 4 | 12 | 43 |
| s, words by Sonnet | 35 | 6 | 14 | 48 |

(Seed 905. By seed, Sonnet's words found 66 or 67 with v, and 51 or 52 of the 60.)

**Expect v to miss, with Sonnet's words, conditions 1, 2 and 3:** on the set it was tuned on it is 3 short of 70 found, brings up a note for 7 ordinary requests more than r, and names 11 wrong topics more. With Opus's words it holds them there with nothing to spare on the first and one on the second. The conditions are left as they are. With Haiku's words an earlier version found 9 of 49.

**s, a smaller version,** was looked for after that: eight stricter rules, all scored once on the same set (`ci/meaning4-1` and `ci/meaning4-2`), so its numbers are fitted too and the new set may give less. Four points alone (47 and 35 found) lost requests that r serves, 36 of 60 with Opus's words where r has 40; s gives those back by leaving the key words as they are in r. Three points when one word is a telling one found 55 to 62 but brought up more wrong notes than r with Sonnet's words (21 and 25). Asking for a telling word in every case, or for five points, found fewer or lost more.

Trial of the probe on this base with r and v on that set (seed 905, `ci/meaning4-1`): the counts were the same on GitHub's Windows, Ubuntu and macOS. An ordinary request took with words 3.2 and 3.4 ms longer on Windows, 1.9 on Ubuntu, 3.6 and 3.1 on macOS; without words it was no slower.
A request of 40,000 letters, r and v: as a session's first 0.41 and 0.56 s on Ubuntu, 1.33 and 1.44 on macOS, 1.79 and 1.94 on Windows; as a later one 0.12 and 0.26, 0.24 and 0.37, 0.62 and 0.82. With s (`ci/meaning4-3`, same seed) the counts of the table were again the same on all three systems, an ordinary request took with words at most 2.4 ms longer, and the long one at most 0.12 s; all its conditions held there. A run took at most 6 min 24 s, on Windows. The user's own Mac was not free for these trials.

Measured on an older base (`55798c4`): a save among 120 notes takes longer when notes have words (median of 15, r and v with words): 114 and 181 ms on Ubuntu, 428 and 557 on Windows, 695 and 830 on macOS; without words it is no slower. Six sessions that saved ten notes each at the same moment, with and without words and with 24 busy processes beside them, kept all 60 every time on Ubuntu and macOS (7 runs each).

## Material

`E245-set/`: 30 new topics with 120 notes, 100 requests that share no word with their note (checked by `dev/meaning/words.py`), 100 ordinary requests, 60 that do share words. Each file is by a fresh agent that saw the notes and its own instruction only; the related words are by agents of three models that saw the notes and the text of the skill
`capture-knowledge`, never a request. They were written on 2026-12-21 after the second version was committed (`f4cd981` on `side/find-by-meaning`) and before the third was chosen. The session that built v has scored nothing on them. It has read one of the 100 requests, which a search for something else printed after the third version was chosen, and no other. Nothing in the
files is changed before the run.

## Counting

`probe.py`, SEED x three not used before (not 901 to 905), on Windows Server 2025, Ubuntu 26.04, macOS 15 and the user's Mac: 12 runs with SEED 2451, 2452 and 2453, each with r, s and v (`E245-probe.py`). The set is new only once, so both are counted in the same run. SEED puts the topics in another order, which decides between topics that fit equally well; the rest has no chance in it, so the 12 runs repeat one result on four systems and are not 12 samples. No session is started.

1. **Counts**, for r, and for s and v without words and with the words of each writer: `found`, `ordinary`, `wrong` (every topic named that is not the needed one, over all 260 requests) and `same`, as in the table above.
2. **Time and text:** the 100 ordinary requests with r and v in turn, three rounds, the best of the three for each request, without words and with those of Opus and of Sonnet; how many texts that name no topic got longer.
3. **A long request:** 40,000 letters with accents, in the language a terminal sets, as the first request of a session and as a later one, three times each with r and v in turn. The best of the three counts, so that one slow moment of a shared machine decides nothing.

## What follows, fixed beforehand

The owner has asked for several changes in one version. So this one comes out together with the others of the same run. Each is stacked on the one before: if this one does not hold, it and those behind it are left out and tested again.

Meant is s. **Released in 0.2.132** if all of these hold in every run, with the words of Opus and with those of Sonnet, each by itself. The two limits on added time (6 and 7) hold for the median of the three seeds of a system, not for each run, because one slow minute on a shared machine had decided experiments 226 and 227:

1. **found is at least 30 of 100;**
2. **ordinary is not higher than with r, and at most 10 of 100;**
3. wrong is not higher than with r;
4. same is not lower than with r;
5. without words, found and same are not lower than with r and ordinary is not higher, so that nobody loses anything before their notes have words;
6. on each system the median of the three seeds' differences, s less r, for an ordinary request is at most 5 ms (10 on Windows, where a program start alone varies by more); and in every run no text that names no topic gets longer;
7. on each system the median of the three seeds' differences for the long request is at most 0.5 s, both as a session's first and as a later one. Whether it stays under 5 s, after which Claude Code stops the hook, is reported and decides nothing: in the trial neither r nor v came near it on this base;
8. every script check passes on all systems, and no part of the script is longer than 600 lines.

**If v holds as well, with at least 70 found in place of 30** and 2 to 7 in the same way, it is released in place of s, once every script check has passed on it on all systems.

If only s holds, item 7 stays open: its yardstick is 70, and the changelog says how many are still missed. If s does not hold, neither is released from this run. If a condition holds with Opus's words only, it does not hold, and the result says so: what is left is then how the words are chosen, not how they are looked up. Haiku's numbers are reported and decide nothing.

## What this cannot show

- Whether a session gives such words while it is busy with other work; the writers had nothing else to do. That needs sessions with a real model (`Second experiment` below).
- Whether Claude would find the topic without the hook. A session sees the list of topics and may pick by meaning itself; only the hook is counted.
- Real requests. All of these were written by models that knew the notes.
- With 30 topics that all have words the test is harder than most homes, and easier than one with a hundred.

## Second experiment, drafted only: it needs the owner's yes

Does a session choose words as good as these? Opus, Sonnet and Haiku, eight sessions each: a small task in a made-up repo in which the user tells three facts of `E245-set/notes.json` on the way. Counted from the files: how many of the 24 facts per model are saved, how many of those with both lists; then the probe's `found` and `ordinary` for the requests that belong to these facts, with the session's words in place of
the writer's. Passed if at least 90% of the saved notes have words and `found` is not more than 10 points below the writer's for the same notes. Not run.

## Departure: Windows is started a second time

Written on 2026-12-22, after the start and before anything was counted on Windows; the results of the other systems had not been read.
All three Windows runs stopped before their first count. Git had checked out `E245-fuller.patch` with Windows line ends there, and so it did not apply to the plugin's files. The repair is one line in `.gitattributes`: patches keep the bytes they have. The probe, the variants, the seeds and the conditions are unchanged. Only the three Windows runs are started again (`ci/e245-windows`); what was counted elsewhere stands.

## Result

Run on GitHub's machines (run 51163237319) and on the user's Mac, after the plan was pushed (`data/e245_found_in_other_words.json`), with notes and requests the session that built it had not scored. Of 100 requests that share no word with their note, s brought up 53 with Opus's words and 42 with Sonnet's; r 2. Ordinary requests that brought up a note: 4 and 6 of 100, r 9. v, the fuller version, found 74 to 75 and 69, with 12 and 14 ordinary ones; 70 were needed for it. An ordinary request took at most 3.5 ms longer. Script checks: 1255 on Ubuntu, 1247 with bash 3.2, 1192 on Windows.

Every condition holds: released in 0.2.132. Together with experiments 234, 235, 236, 239, 240, 241, 242, 243, 244, which were tested side by side with it: the owner has asked for several changes in one version.
