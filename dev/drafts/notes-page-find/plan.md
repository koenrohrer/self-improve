# Experiment 330: does somebody who looks for a note find it on the notes page, and change or remove it?

**Written on 2026-12-25, before the count. By script, no session with a model.** It gives the notes page its first value on `dev/SCOREBOARD.md` and tries one change. (If 330 is taken when this is joined, it gets the next free number.)

**The searcher is a script, not a person.** It knows words of the note and types them. It cannot show whether a real person understands the page, thinks of such words, or trusts it. That still needs somebody to watch (row 21).

## What a first look showed

The page of 0.2.137 in a browser, with 31, 125 and 365 made-up notes, at 1280 x 800 and 390 x 844, used as somebody who does not know the plugin:

- **Worst: the search box.** It finds a note only if what is typed stands in it exactly like that, side by side. "friday deploys" finds nothing, although the note says "No deploys to production on Fridays after 14:00". So do "webhook 401", "budget default" and "service account owner": 16 of 21 phrases found nothing. The page then says "No notes or skills match that filter", which reads as if the note did not exist.
- Without the search the way is long: 365 notes are 39,000 pixels on a desktop and 65,000 on a phone.
- Opening, changing, removing and copying went without a hitch at both widths.
- Smaller, not part of this: with 92 files some names under the rings run into the number beside them.

## The change

`variant.patch`, in `dev/notes-page.src.html` and the built template. What is typed is looked for as it stands, as today. **Only when nothing has it like that**, each word is looked for by itself: a note has to have all of them, in any order, and the ending of a long word may differ (deploy, deploys). Wherever 0.2.137 finds something, the result stays the same.

Tried on the practice notes and dropped: without the endings (98 instead of 110 of 114 below), and always word by word (it lost 88 of the results that 0.2.137 shows on the screen, with phrases like "use the").

## Material

- **Practice:** `E280-set/work` and `dev/meaning`, 60 topics, 240 notes. The change and the limits were chosen on them.
- **Count:** the sets of E272, E273 and E280, 90 topics, 360 notes, seed 3301. The notes are not new, but no page or search was tried on them. While writing this, two topic names and the four notes of one topic of each set, and a few requests, were seen. No phrase of the count was.
- Homes with one set (120 notes) and with all three (360), each at both widths.

What is typed, for each note, drawn by the seed:

| Kind | What | What it stands for |
|---|---|---|
| **own words** (the main count) | two or three words of a request that a model wrote for an earlier experiment, those that are also in the note, in the form and order of the request | somebody who remembers the matter, not the sentence |
| two words | two words of the note in any order | the easy case. The change finds these almost by definition |
| topic and word | the topic's name and a word | |
| any words | the two longest words of such a request, also if the note does not have them | the hard case; reported, no condition |
| one word, as written | one word; two words side by side | must not get worse |
| nowhere | a word of a note and one that is in no note | must show nothing |

A note counts as found when its whole text is on the screen after typing, without scrolling. For 30 notes at each width the script goes the whole way: it types key by key, opens the note, changes or removes it, copies, hands the text to the real prompt hook, and reads the files.

## Arms

r: the plugin of 0.2.137, `79b41ee`. v: the same with `variant.patch`. If 0.2.138 is out before the count, r is that plugin and v that one with the same patch, which applies on top of its change to the page.

## Conditions, fixed before the count

`judge.py` judges 1 to 6. Something missing is a NO. Counted once.

1. **Found:** of the searches with own words, v has at least 80% on the screen, in each of the four cases (two sizes, two widths), and more than r (exact one-sided test on the pairs, p at most 0.01).
2. **Nothing lost:** wherever r shows something, v shows as many notes, and the note that was looked for just as well. 0 exceptions.
3. **Nothing made up:** of 180 searches with a word that is in no note, v shows something in at most 3, in each case.
4. **No flood:** where r shows nothing and v something, v shows at most 3 notes in the median and never more than 12.
5. **The whole way:** v ends with the right files in at least 54 of 60; no wrong file in either arm; typing key by key gives the same as the phrase at once.
6. **Time:** one input takes v at most 15 ms longer, in the median.
7. `dev/test_page.py` with `tests.patch` and `dev/test_page_edit.py` pass on v.

## What follows

- The scoreboard gets r's count of own words with 360 notes on a desktop, and "any words" beside it, whatever v does. "By script, not a person" stands with it.
- All seven hold: the change can go into a later release, with every check of `dev/RELEASING.md` on that commit. One does not: it stays out, and a second try gets other notes.
- "any words" shows what is left. If v finds less than half of them, the next try is about what the page says when no note has every word.

## How to run it

From the top of the repo, about four minutes, no key needed: `python3 dev/drafts/notes-page-find/probe.py <plugin r> <plugin v> out.jsonl`, then `python3 dev/drafts/notes-page-find/judge.py out.jsonl`. With `--trial` it takes the practice notes, and the judge then says that the file is not whole. Needs `playwright` and Chromium. Linux is enough for conditions 1 to 6, because the change is in the page alone.

## Trial, on the practice notes

| | r | v |
|---|---|---|
| **own words**, in each of the four cases | 14 of 114 | 110 of 114 |
| two words | 12 of 240 | 240 of 240 |
| topic and word | 18 of 240 | 238 of 240 |
| any words | 3 of 120 | 34 of 120 |
| one word, 240 notes, phone | 179 of 240 | 179 of 240 |
| nowhere: something shown | 0 of 120 | 0 of 120 |
| the whole way, files right | 2 of 40 | 40 of 40 |
| one input, desktop and phone | 24 and 34 ms | 25 and 36 ms |

Results of r that v changes: 0 of 2,120. Shown where r shows nothing: 1 note in the median, 4 at most. `test_page.py` 799 of 799 and `test_page_edit.py` 169 of 169 on v. The first of the three new checks in `tests.patch` fails without the change.

## What this cannot show

- Real people, and which words they type. Whole questions ("who owns ...") were not tried: a small word that the note does not have still ends in nothing.
- Other languages than English, notes with other wording, Safari and Firefox.
- A phone as people have it: the page is a file on the computer, so the narrow width stands for a narrow window.
- Finding a note by leafing through the page.
- Too many notes for short words. The script never types a word of fewer than four letters, and such a word is also found inside a longer one ("ops" in "stops"). Tried at the join, by a copy of the search in Python on the practice notes: of 99 searches with a short word and another word of the same note, 7 also showed a note that has the short word only inside another word, 6 notes at most. Searches made only of small words, such as "i m", showed up to 207 of 240; no condition would notice that.
- Whether what is shown is the right note, where only wrong ones are shown. Condition 4 counts how many are shown, not which. On the practice notes that was 3 of the 32 "any words" searches that showed something, and none of the other kinds.
