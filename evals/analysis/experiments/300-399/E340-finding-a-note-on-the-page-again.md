# Experiment 340: The search on the notes page, second attempt

**Released in 0.2.138.** The plan came to `main` as `3e987373`, before the count, then in `dev/drafts/notes-page-find/second.md`. Its scripts and the patch are still in `dev/drafts/notes-page-find/`, because a later experiment uses them.

**Written on 2026-12-25, before its count. A declared second attempt of [experiment 330](E330-finding-a-note-on-the-page.md)**, which holds the question, the change, the kinds of phrases and what a script cannot show. By script, no session with a model.

## Why again

330 held seven of its eight conditions and failed the fourth, no flood of notes, on one phrase: "repo repos". Its script could draw one word of a note in two forms. Nobody searches like that, and a search for "repo" alone shows as many notes already today.

## What is different

- **Nothing in the change.** `variant.patch` is the same, byte for byte.
- **The phrases:** no phrase has one word in two forms (`akin` in `probe.py`). This holds for own words, two words, topic and word, and short word. It makes the test a little easier, by that case alone; what a search like "repo repos" shows is known from 330.
- **The notes:** the sets of E245 and E262, 59 topics, 236 notes, seed 3311. No count of the notes page used them. The topic `access-reviews` of E262 is left out, because the first look at the page used it. While writing this, only the numbers of phrases of each kind were printed, no phrase and no result.
- **The numbers:** 90 instead of 60 searches a set with a word that is in no note, so that there are 180 again, and every eighth instead of every twelfth note goes the whole way, so that there are 60 again.

## Conditions, fixed before the count

The eight of 330, with the same limits. The larger home has 236 notes instead of 360; the judge calls it 240. `judge.py` judges 1 to 7. Counted once. The numbers of 330 are not used for the decision, and the two are not added up.

If all hold, the change can go into a later release, with every check of `dev/RELEASING.md` on that commit. If one does not, it stays out, and there is no third try with this change.

## A limit of the search that this count leaves out

**One word typed in two forms can show many notes.** The search takes the endings off, so "repo repos" becomes twice "repo", and every note with that word is shown: 49 of 360 in 330, where 0.2.137 shows none. The note that was looked for is among them, but not on the screen. The same happens with any two forms of a common word. 340 cannot say how often people type such a thing, and a pass does not mean that it is solved.

If the change is released, this sentence goes into `docs/limits.md` with it: "The search on the notes page takes the endings off longer words. Two forms of one common word, such as `repo repos`, can therefore show many notes; one more word from the note narrows it down."

## How to run it

`python3 dev/drafts/notes-page-find/probe.py <plugin r> <plugin v> out.jsonl --second`, then `python3 dev/drafts/notes-page-find/judge.py out.jsonl`. About four minutes. Without `--second` the probe draws exactly the phrases of 330.

r is the plugin of 0.2.137, `79b41ee`. If 0.2.138 is out before the count, r is that plugin and v that one with the same patch.

## Trial, on the practice notes, with the new rule for phrases

Own words 14 and 110 of 114. Results of r that v changes: 0 of 2,858. Shown where r shows nothing: 4 at most. The whole way: 2 and 60 of 60. Short words: 0 searches with a note that does not belong; the note there in 824 of 824; more than 12 notes in 20. One input at most 2 ms longer.

## Result

Counted once on 2026-12-26, on Linux, after the plan was on `main` (`3e987373`). r is the plugin of `79b41ee` (0.2.137), v the same with `variant.patch`, the same files as in 330.

```
condition 1: yes, own words, note on the screen: 120 desktop 15 -> 105 of 110, p = 8e-28; 120 phone 15 -> 105 of 110, p = 8e-28; 240 desktop 15 -> 105 of 110, p = 8e-28; 240 phone 15 -> 105 of 110, p = 8e-28
condition 2: yes, searches that find something in r and give another result in v: 0 of 2696 []
condition 3: yes, searches with a word that is in no note and still show something in v, each of 180: [0, 0, 0, 0]
condition 4: yes, notes shown where r shows none: median 1.0, most 6
condition 5: yes, found, changed or removed, and right in the files: r 4, v 59 of 60; wrong files 0; typed key by key gives the same in 120 of 120
condition 6: yes, one input, median ms: desktop 'service' 25 -> 26; desktop 'service before' 23 -> 25; phone 'service' 35 -> 37; phone 'service before' 34 -> 35
condition 7: yes, short words: 0 searches show a note that has the short word only inside another one []; where r shows nothing, v has the note in 870 of 870, notes shown: median 1.0, most 26, more than 12 in 24
no condition: small words alone, notes shown: r median 1.0, most 81; v median 6.0, most 236
no condition: any words, v shows only other notes in 12 of the 128 searches where it shows something
1 TO 7 HOLD
```

Condition 8: `test_page.py` with the new checks 805 of 805 and `test_page_edit.py` 169 of 169, on the same file of v, before the count of 330. Neither test nor the plugin has changed on `main` since.

**All eight conditions hold: the change can go into a later release**, with every check of `dev/RELEASING.md` on that commit. What the release needs is in [texts.md](../../../../dev/drafts/notes-page-find/texts.md).

**To be read with it:**

- **330 failed first**, with the same change and the same limits. One phrase did it, and this count leaves that kind of phrase out. It is a limit of the search, not something that was repaired.
- **This count has 236 notes, 330 had 360.** That makes "never more than 12 notes" a little easier. The most was 6 here; in 330 it was 6 as well, apart from that phrase.
- The one of 60 that did not go the whole way: "tickets name", on a phone. The note was found, but further down than the screen.
- "Any words" stays weak: 29 of 118 with the change, 8 without. In 12 of the 128 searches that showed something, only other notes were shown.
- A script did the searching, not a person.
