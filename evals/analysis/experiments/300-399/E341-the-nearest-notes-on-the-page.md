# Experiment 341: The notes page shows the nearest notes when none has every word

**Released in 0.2.139.** The plan was on `main` before the count, first written in `40f7f049`, then in `dev/drafts/notes-page-nearest/plan.md`. Its scripts and patches now lie in `E341-set/`, as they were; where they name a path, it is the old one.

**Written on 2026-12-26, before the count. By script, no session with a model. The searcher is a script, not a person.** It builds on [experiment 340](E340-finding-a-note-on-the-page-again.md), whose change finds a note by its words in any order and waits for a release.

## Why

With the change of 340 every word has to be in the note. One word that is not there, and the page shows nothing: 29 of 118 such searches found their note. A whole question never does.

## The change

`variant.patch`, on top of `ffead965` (the page of 0.2.138) with `../notes-page-find/variant.patch`. **Only when the search would show nothing**, the page shows at most five notes that have some of the words, under the line "Nothing has all of these words. These have some of them:". A word that few notes have counts more. The file with the nearest note stands first, and Enter opens that note.

**When a note is near.** Only a word of four letters or more (without its ending) that at most a twentieth of the notes have, or three notes, makes a note near. When four or more such long words are typed, a note needs two of them, so a whole question has to meet more than one word by chance. When no note is near, the page says that nothing matches, as before.

This rule came before any count, after a review of the first draft: there "walrus the" and "how do i saffron" showed five notes, and so did nearly every question about something that no note covers.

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

**The rule for near, on the same practice notes** (by script, each request against the 120 notes of its own set or of the other one):

| | any long word is enough | two of them when four or more are typed (chosen) |
|---|---|---|
| first words: the note among the five | 84 of 98 | 84 of 98 |
| whole question: the note among the five | 113 of 120 | 106 of 120 |
| **a question that no note answers: notes shown** | 119 of 120 | **24 of 120** |
| an ordinary request that has nothing to do with the notes: notes shown | 478 of 500 | 94 of 500 |
| three words about something no note covers: notes shown | 102 of 120 | 102 of 120 |

**Is it misleading?** With the rule I think it is worth a count. A question without an answer mostly shows nothing. Three words about something the notes do not cover still show some notes in most cases, because one long word in common is enough there; asking for two would lose 34 of the 84 first-words searches. The line above the notes says that none has all the words, and the words they do have are lit. Whether people read it that way, a script cannot say.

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
| small word | such a word beside a small one, "walrus the", "how do i saffron" |
| common word | such a word beside one that more than a twentieth of the notes have |
| question elsewhere | the questions of E245, asked in the home that has only E50: no note there was written for them |
| first words elsewhere | their first three telling words, asked there; reported, no condition |

E50 has no requests that belong to one note, so the first two kinds come from 60 requests.

## Arms

r: 0.2.138 with `../notes-page-find/variant.patch` if it does not have it yet; before that release `ffead965` with it. v: r with `variant.patch`.

## Conditions, fixed before the count

`judge.py` judges 1 to 7. Something missing is a NO. Counted once. "Found" means that the whole note is on the screen without scrolling.

1. **Requests:** in every home v finds the note with the first words in at least 65% on a desktop and 50% on a phone, with the whole question in at least 75% and 60%, and each more often than r (exact one-sided test on the pairs, p at most 0.01).
2. **One wrong word:** at least 85% on a desktop and 75% on a phone, and more often than r (as above).
3. **Nothing changed:** wherever r shows something, v shows as many notes, the note just as well, and no heading. 0 exceptions.
4. **Honest:** where r shows nothing, v never shows more than five notes, never notes without the heading and never the heading without notes. Strangers, a small word and a common word show nothing, without exception.
5. **The whole way:** after a search with one wrong word the right file is right in at least 48 of 60; no wrong file in either arm.
6. **Time:** one input takes v at most 5 ms longer with one word, and 25 ms with a question of 20 words, in the median.
7. **Questions without an answer:** at most 40% of the questions elsewhere show notes.
8. `dev/test_page.py` with both `tests.patch` files and `dev/test_page_edit.py` pass on v.

**One older check changes, openly:** "a note has to have every word" wanted nothing on the screen for "retry zebra". Now the note about retries stands there under its heading, and the check asks for that. The check that "ode" is not found inside "node" ("ode per") stays as 340 has it: both words are short, so no note is near and nothing is shown, and without the rule for short words it fails (tried). "ode zebra" would prove nothing, because a short word makes no note near in either case.

**The size limit stays.** The page has 130,638 bytes with everything, 130,734 are allowed. `dev/build.py` now writes small functions of the page's script the short way (`x => y`), which saves 862 bytes; the source stays as it is. Only functions without a `this` or `arguments` of their own are touched.

## What follows

The numbers for questions elsewhere stand beside the result, whatever it is, and go into `docs/limits.md` with a release.

This goes into `docs/limits.md` too: "When no note has all the words you typed, the page shows up to five that have some of them. One ordinary word such as `with` or `when` can be enough for that, so these notes may have nothing to do with what you look for."

All hold: the change can go into a release after or together with 340's. One does not: it stays out, and 340's change is not touched by that. A second try would need notes that nobody has used, and I found no such set left in the repo; making one takes a model.

## How to run it

`python3 dev/drafts/notes-page-nearest/probe.py <plugin r> <plugin v> out.jsonl`, then `python3 dev/drafts/notes-page-nearest/judge.py out.jsonl`. About four minutes; `--trial` takes the practice notes. It uses `../notes-page-find/probe.py`, so the two folders move together.

## Trial, in the browser, on the practice notes

```
condition 1: yes, first words: 280w desktop 10 -> 52 of 60; 280w phone 10 -> 46 of 60; meaning desktop 7 -> 47 of 60; meaning phone 7 -> 38 of 60; 280w+meaning desktop 17 -> 95 of 120; 280w+meaning phone 17 -> 79 of 120 | whole question: 280w desktop 0 -> 55 of 60; 280w phone 0 -> 54 of 60; meaning desktop 0 -> 52 of 60; meaning phone 0 -> 50 of 60; 280w+meaning desktop 0 -> 107 of 120; 280w+meaning phone 0 -> 104 of 120
condition 2: yes, one wrong word: 280w desktop 0 -> 118 of 120; 280w phone 0 -> 114 of 120; meaning desktop 0 -> 118 of 120; meaning phone 0 -> 107 of 120; 280w+meaning desktop 0 -> 234 of 240; 280w+meaning phone 0 -> 211 of 240
condition 3: yes, searches that find something in r and look different in v: 0 of 3122 []
condition 4: yes, where r shows nothing: more than 5 notes, or notes without the heading, or the heading without notes, in 0 of 2942; of 544 searches whose words are nowhere, small or in many notes, 0 show something []
condition 5: yes, one wrong word, found, changed or removed, and right in the files: r 0, v 57 of 60; Enter opened the note at once in 50; wrong files 0
condition 6: yes, one input, median ms: desktop, 1 words 26 -> 26; desktop, 20 words 48 -> 59; phone, 1 words 38 -> 37; phone, 20 words 63 -> 67
condition 7: yes, questions that no note answers and that show notes all the same: 14 of 60, 14 of 60
no condition: three words about something no note covers show notes all the same in 53 of 60, 53 of 60
no condition: any words: 280w desktop 21 -> 47 of 60; 280w phone 21 -> 42 of 60; meaning desktop 13 -> 44 of 60; meaning phone 13 -> 38 of 60; 280w+meaning desktop 34 -> 89 of 120; 280w+meaning phone 34 -> 74 of 120
1 TO 7 HOLD
```

The limits were set after a trial. `test_page.py` 810 of 810 and `test_page_edit.py` 169 of 169 on v. Of the new checks two fail on r.

## What this cannot show

- Real people, their words, and whether five notes that may all be wrong bother them. In the trial three words about something that no note covers showed notes in 53 of 60 searches, a whole question in 14 of 60.
- The first two kinds rest on 60 requests by a model, each written to share a word with its note.
- Quite different words: idea 1 finds next to nothing there.
- Other languages than English, Safari and Firefox. On a phone the nearest note is often on the screen, but seldom all five.
- **An ordinary word of four letters or more still makes notes near.** "walrus with" or "when saffron" shows the notes that have "with" or "when", as long as few notes have it. A review of this plan found that in about 40% of its tries, 21% with 6 notes and 49% with 120. Tried again by script on the practice notes, "walrus" beside each of 70 such words: 14 with 6 notes, 20 with 30, 33 with 120, 42 with 240. No condition looks at it: the common words of condition 4 are those that many of the notes have. A list of such words is not worth it here: 33 different ones did it with 120 notes, and 96 bytes are left for about seven.
- **A short word alone does not lead to a note:** "api walrus" shows nothing, although a note may be about the API. The same for a word that many notes have.
- One word that no note has: there is nothing near it, so nothing is shown.

## Result

Counted once on 2026-12-26, on Linux, after the plan was on `main` (`e3ef6ddd`). r is the plugin of `ffead965` with the change of 340, v the same with `variant.patch`; both are the files the trial ran on.

```
condition 1: yes, first words: 245 desktop 7 -> 54 of 60; 245 phone 7 -> 45 of 60; 245+50 desktop 7 -> 53 of 60; 245+50 phone 7 -> 42 of 60 | whole question: 245 desktop 0 -> 48 of 60; 245 phone 0 -> 47 of 60; 245+50 desktop 0 -> 51 of 60; 245+50 phone 0 -> 49 of 60
condition 2: yes, one wrong word: 245 desktop 1 -> 118 of 120; 245 phone 1 -> 110 of 120; 50 desktop 0 -> 113 of 120; 50 phone 0 -> 103 of 120; 245+50 desktop 1 -> 232 of 240; 245+50 phone 1 -> 205 of 240
condition 3: yes, searches that find something in r and look different in v: 0 of 2986 []
condition 4: yes, where r shows nothing: more than 5 notes, or notes without the heading, or the heading without notes, in 0 of 2358; of 544 searches whose words are nowhere, small or in many notes, 0 show something []
condition 5: yes, one wrong word, found, changed or removed, and right in the files: r 0, v 53 of 60; Enter opened the note at once in 44; wrong files 0
condition 6: yes, one input, median ms: desktop, 1 words 26 -> 25; desktop, 20 words 46 -> 48; phone, 1 words 33 -> 34; phone, 20 words 60 -> 61
condition 7: yes, questions that no note answers and that show notes all the same: 10 of 60, 10 of 60
no condition: three words about something no note covers show notes all the same in 43 of 60, 43 of 60
no condition: any words: 245 desktop 14 -> 47 of 60; 245 phone 14 -> 39 of 60; 245+50 desktop 14 -> 43 of 60; 245+50 phone 14 -> 34 of 60
1 TO 7 HOLD
```

Condition 8: `test_page.py` with both `tests.patch` files 810 of 810 and `test_page_edit.py` 169 of 169, on v.

**All eight conditions hold: the change can go into a release after or together with 340's**, with every check of `dev/RELEASING.md` on that commit. What the release needs is in [texts.md](E341-set/texts.md).

**To be read with it:**

- **Notes where none belongs:** a whole question that no note answers showed notes in 10 of 60 searches, its first three words in 43 of 60. The second number has no condition, and it is high: somebody who looks for a thing that was never saved mostly sees some notes, under the line that says none has all the words.
- **Notes, but not the right one,** with 240 notes on a desktop: first words 7 of 60, whole question 2 of 60 (7 more showed nothing), one wrong word 7 of 240.
- **On a phone it is weaker:** 42 instead of 53 of 60 with first words. Six of the seven that did not go the whole way were there, all because the note was not on the screen.
- The requests come from one set, E245, that 340 had used with other phrases for the most part. The notes of E50 were new to the page.
- A script did the searching, not a person.
