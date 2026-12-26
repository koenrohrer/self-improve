# Experiment 341: on the notes page, the nearest notes when no note has every word

**Written on 2026-12-26, before the count. By script, no session with a model. The searcher is a script, not a person.** It builds on [experiment 340](../notes-page-find/second.md), whose change finds a note by its words in any order and waits for a release.

## Why

With the change of 340 every word has to be in the note. One word that is not there, and the page shows nothing: 29 of 118 such searches found their note. A whole question never does.

## The change

`variant.patch`, on top of `../notes-page-find/variant.patch`. **Only when the search would show nothing**, the page shows at most five notes that have some of the words, under the line "Nothing has all of these words. The nearest:". A word that few notes have counts more, so "the" counts almost nothing. The file with the nearest note stands first, and Enter opens that note. When no note has any of the words, it says so as before.

## Two ideas, on the practice notes

Practice: `E280-set/work` and `dev/meaning`, 60 topics, 240 notes. Worked out by script, without a browser: of the searches where 340's change shows nothing, how often is the note among the five nearest? 240 notes together, 120 requests of each kind that share a word with their note, and 420 that share none:

| What is typed | nothing shown today | 1: nearest by the note's own words | 2: also by the note's example requests |
|---|---|---|---|
| first three telling words of a request | 98 | 73 | 90 |
| the two longest | 82 | 44 | 54 |
| three words of a request that shares none with its note | 420 | 2 | 220 |

The last column is the mean of the examples by Opus and by Sonnet. The same picture came from the sets of E262, E272, E273 and E280.

- **Idea 1 is planned here.** It is in the page alone and works for every note.
- **Idea 2 helps more with quite different words**, but it is a change of another size: the page would have to carry every note's example requests, about 800 letters a note, both page builders would have to write them, and notes without examples gain nothing. Notes that no try has used would also need new examples, so sessions with a model. It is not planned; it is worth a question to the owner if 341 passes.
- Five notes and not three: with three the note was among them in 54 of 98 instead of 73.

## Material

The sets of E245 (30 topics, 120 notes) and E50 (20 of its 24 topics, 120 notes; the other four have the same names as topics of E245), seed 3411. The page was never searched with E50. E245 was in the count of 340, with other phrases for the most part, but nothing here was tried on it. While writing this, only the numbers of topics and notes were printed. Three homes: each set alone, and both.

| Kind | What |
|---|---|
| **first words** (E245) | the first three telling words of a request that a model wrote for an earlier experiment, also when the note does not have them |
| **whole question** (E245) | that request as it stands |
| one wrong word | two words of the note and one from another topic that this note does not have, in any order |
| any words (E245) | the two longest words of the request; reported, no condition |
| two words, one word, as written | must stay as they are |
| strangers | two words that are in no note |

E50 has no requests that belong to one note, so the first two kinds come from 60 requests.

## Arms

r: the newest release on the day of the count, with `../notes-page-find/variant.patch` if it does not have it yet. v: r with `variant.patch`.

## Conditions, fixed before the count

`judge.py` judges 1 to 6. Something missing is a NO. Counted once. "Found" means that the whole note is on the screen without scrolling.

1. **Requests:** in every home v finds the note with the first words in at least 65% on a desktop and 50% on a phone, with the whole question in at least 75% and 60%, and each more often than r (exact one-sided test on the pairs, p at most 0.01).
2. **One wrong word:** at least 85% on a desktop and 75% on a phone, and more often than r (as above).
3. **Nothing changed:** wherever r shows something, v shows as many notes, the note just as well, and no heading. 0 exceptions.
4. **Honest:** where r shows nothing, v never shows more than five notes, never notes without the heading and never the heading without notes. Words that are in no note show nothing.
5. **The whole way:** after a search with one wrong word the right file is right in at least 48 of 60; no wrong file in either arm.
6. **Time:** one input takes v at most 5 ms longer with one word, and 25 ms with a question of 20 words, in the median.
7. `dev/test_page.py` with both `tests.patch` files and `dev/test_page_edit.py` pass on v.

**Two older checks change, openly.** Two of the checks that came with 340 wanted nothing on the screen where the nearest notes now stand; they ask for the heading instead. And the page may grow: the check allows 7,000 instead of 6,000 bytes more than 0.2.86. The change needs 761 (131,488 in all, before the cuts of 0.2.138).

## What follows

All hold: the change can go into a release after or together with 340's. One does not: it stays out, and 340's change is not touched by that. A second try would need notes that nobody has used, and I found no such set left in the repo; making one takes a model.

## How to run it

`python3 dev/drafts/notes-page-nearest/probe.py <plugin r> <plugin v> out.jsonl`, then `python3 dev/drafts/notes-page-nearest/judge.py out.jsonl`. About four minutes; `--trial` takes the practice notes. It uses `../notes-page-find/probe.py`, so the two folders move together.

## Trial, in the browser, on the practice notes

```
condition 1: yes, first words: 280w desktop 10 -> 52 of 60; 280w phone 10 -> 46 of 60; meaning desktop 7 -> 48 of 60; meaning phone 7 -> 38 of 60; 280w+meaning desktop 17 -> 95 of 120; 280w+meaning phone 17 -> 79 of 120 | whole question: 280w desktop 0 -> 58 of 60; 280w phone 0 -> 50 of 60; meaning desktop 0 -> 55 of 60; meaning phone 0 -> 48 of 60; 280w+meaning desktop 0 -> 110 of 120; 280w+meaning phone 0 -> 92 of 120
condition 2: yes, one wrong word: 280w desktop 0 -> 120 of 120; 280w phone 0 -> 114 of 120; meaning desktop 0 -> 119 of 120; meaning phone 0 -> 106 of 120; 280w+meaning desktop 0 -> 237 of 240; 280w+meaning phone 0 -> 211 of 240
condition 3: yes, searches that find something in r and look different in v: 0 of 3122 []
condition 4: yes, where r shows nothing: more than 5 notes, or notes without the heading, or the heading without notes, in 0 of 2398; words that are in no note show something in 0
condition 5: yes, one wrong word, found, changed or removed, and right in the files: r 0, v 57 of 60; Enter opened the note at once in 50; wrong files 0
condition 6: yes, one input, median ms: desktop, 1 words 25 -> 25; desktop, 20 words 44 -> 58; phone, 1 words 35 -> 36; phone, 20 words 61 -> 66
no condition: any words: 280w desktop 21 -> 47 of 60; 280w phone 21 -> 42 of 60; meaning desktop 13 -> 45 of 60; meaning phone 13 -> 39 of 60; 280w+meaning desktop 34 -> 89 of 120; 280w+meaning phone 34 -> 74 of 120
1 TO 6 HOLD
```

The limits were set after this trial. `test_page.py` 807 of 807 and `test_page_edit.py` 169 of 169 on v.

## What this cannot show

- Real people, their words, and whether five notes that may all be wrong bother them. In the trial, 25 of 120 searches with first words showed notes without the right one among them.
- The first two kinds rest on 60 requests by a model, each written to share a word with its note.
- Quite different words: idea 1 finds next to nothing there.
- Other languages than English, Safari and Firefox. On a phone the nearest note is often on the screen, but seldom all five.
- One word that no note has: there is nothing near it, so nothing is shown.
