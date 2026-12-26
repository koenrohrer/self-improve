# Experiment 330: Does somebody who looks for a note find it on the notes page, and change or remove it?

**Not released: condition 4 failed. The second try is experiment 340.** The plan came to `main` as `d73a8894`, before the count, then in `dev/drafts/notes-page-find/plan.md`. Its scripts and the patch are still in `dev/drafts/notes-page-find/`, because a later experiment uses them.

**Written on 2026-12-25, before the count, and changed once before it: short words (below). By script, no session with a model.** It gives the notes page its first value on `dev/SCOREBOARD.md` and tries one change. (If 330 is taken when this is joined, it gets the next free number.)

**The searcher is a script, not a person.** It knows words of the note and types them. It cannot show whether a real person understands the page, thinks of such words, or trusts it. That still needs somebody to watch (row 21).

## What a first look showed

The page of 0.2.137 in a browser, with 31, 125 and 365 made-up notes, at 1280 x 800 and 390 x 844, used as somebody who does not know the plugin:

- **Worst: the search box.** It finds a note only if what is typed stands in it exactly like that, side by side. "friday deploys" finds nothing, although the note says "No deploys to production on Fridays after 14:00". So do "webhook 401", "budget default" and "service account owner": 16 of 21 phrases found nothing. The page then says "No notes or skills match that filter", which reads as if the note did not exist.
- Without the search the way is long: 365 notes are 39,000 pixels on a desktop and 65,000 on a phone.
- Opening, changing, removing and copying went without a hitch at both widths.
- Smaller, not part of this: with 92 files some names under the rings run into the number beside them.

## The change

`variant.patch`, in `dev/notes-page.src.html` and the built template. What is typed is looked for as it stands, as today. **Only when nothing has it like that**, each word is looked for by itself: a note has to have all of them, in any order, and the ending of a long word may differ (deploy, deploys). A word of up to three letters counts only where a word starts: "ops" is found in "ops-team" and "PROD_OPS", not in "stops". Wherever 0.2.137 finds something, the result stays the same.

**The rule for short words was added after the plan was first on `main`** (`63dd6f6`) and before any count. The join had found that such a word also counted inside longer ones. The practice notes alone were used for it: without the rule 40 of 240 searches with a short word showed notes that have it only inside another word, up to 16 of them; with it none.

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
| short word | a word of the note with up to three letters, often a small one like "the", and a longer one | the gap found at the join |
| small words | two such words, some broken off after one letter | what stands there while somebody is still typing; reported, no condition |
| one word, as written | one word; two words side by side | must not get worse |
| nowhere | a word of a note and one that is in no note | must show nothing |

A note counts as found when its whole text is on the screen after typing, without scrolling. For 30 notes at each width the script goes the whole way: it types key by key, opens the note, changes or removes it, copies, hands the text to the real prompt hook, and reads the files.

## Arms

r: the plugin of 0.2.137, `79b41ee`. v: the same with `variant.patch`. If 0.2.138 is out before the count, r is that plugin and v that one with the same patch, which applies on top of its change to the page.

## Conditions, fixed before the count

`judge.py` judges 1 to 7. Something missing is a NO. Counted once.

1. **Found:** of the searches with own words, v has at least 80% on the screen, in each of the four cases (two sizes, two widths), and more than r (exact one-sided test on the pairs, p at most 0.01).
2. **Nothing lost:** wherever r shows something, v shows as many notes, and the note that was looked for just as well. 0 exceptions.
3. **Nothing made up:** of 180 searches with a word that is in no note, v shows something in at most 3, in each case.
4. **No flood:** where r shows nothing and v something, v shows at most 3 notes in the median and never more than 12. Short words have a rule of their own (7), small words none.
5. **The whole way:** v ends with the right files in at least 54 of 60; no wrong file in either arm; typing key by key gives the same as the phrase at once.
6. **Time:** one input takes v at most 15 ms longer, in the median.
7. **Short words:** no search shows a note that has the short word only inside another word (the probe works that out by itself, with code of its own). Where r shows nothing, v has the note in at least 95%, shows at most 3 notes in the median, and more than 12 in at most 5% of these searches.
8. `dev/test_page.py` with `tests.patch` and `dev/test_page_edit.py` pass on v.

## What follows

- The scoreboard gets r's count of own words with 360 notes on a desktop, and "any words" beside it, whatever v does. "By script, not a person" stands with it.
- All eight hold: the change can go into a later release, with every check of `dev/RELEASING.md` on that commit. One does not: it stays out, and a second try gets other notes.
- "any words" shows what is left. If v finds less than half of them, the next try is about what the page says when no note has every word.

## How to run it

From the top of the repo, about five minutes, no key needed: `python3 dev/drafts/notes-page-find/probe.py <plugin r> <plugin v> out.jsonl`, then `python3 dev/drafts/notes-page-find/judge.py out.jsonl`. With `--trial` it takes the practice notes, and the judge then says that the file is not whole. Needs `playwright` and Chromium. Linux is enough for conditions 1 to 7, because the change is in the page alone.

## Trial, on the practice notes, with the rule for short words

| | r | v |
|---|---|---|
| **own words**, in each of the four cases | 14 of 114 | 110 of 114 |
| two words | 12 of 240 | 240 of 240 |
| topic and word | 18 of 240 | 238 of 240 |
| short word, 240 notes, desktop | 12 of 240 | 210 of 240, and 16 more further down the page |
| any words | 3 of 120 | 34 of 120 |
| one word, 240 notes, phone | 179 of 240 | 179 of 240 |
| nowhere: something shown | 0 of 120 | 0 of 120 |
| the whole way, files right | 2 of 40 | 40 of 40 |
| one input, desktop and phone | 24 and 35 ms | 26 and 38 ms |

Results of r that v changes: 0 of 2,832. Shown where r shows nothing, without short and small words: 1 note in the median, 4 at most. Short words: 0 searches with a note that does not belong; where r shows nothing, v has the note in 864 of 864, 1 note in the median, 31 at most ("user not"), more than 12 in 22. The limit in condition 7 was set after seeing these numbers. Small words alone: 2 notes in the median with r and 6 with v, 57 and 188 at most. "Any words": in 14 of the 150 searches where v shows something, the note is not among them; the judge prints that number.

`test_page.py` with the new checks 805 of 805 and `test_page_edit.py` 169 of 169 on v. Of the six new checks two fail on r, and "a short word is not found inside a longer one" fails without the rule.

## What this cannot show

- Real people, and which words they type. Whole questions ("who owns ...") were not tried: a small word that the note does not have still ends in nothing.
- Other languages than English, notes with other wording, Safari and Firefox.
- A phone as people have it: the page is a file on the computer, so the narrow width stands for a narrow window.
- Finding a note by leafing through the page.
- Whether many notes for small words alone ("a to" shows most of them) bother anybody. That comes from words nobody looks for, or from half a phrase, and the last letters settle it. No condition looks at it; the judge prints it.
- Whether what is shown is the right note, where only wrong ones are shown. Condition 4 counts how many are shown, not which. The judge prints how often that happens with "any words"; no condition looks at it.

## Result

Counted once on 2026-12-25, on Linux, after the plan was on `main` (`5752704`). r is the plugin of `79b41ee`, v the same with `variant.patch`; the file of v was compared with the one that the tests in condition 8 had run on, and is the same.

```
condition 1: yes, own words, note on the screen: 120 desktop 33 -> 157 of 167, p = 5e-38; 120 phone 33 -> 157 of 167, p = 5e-38; 360 desktop 33 -> 157 of 167, p = 5e-38; 360 phone 32 -> 156 of 167, p = 5e-38
condition 2: yes, searches that find something in r and give another result in v: 0 of 4242 []
condition 3: yes, searches with a word that is in no note and still show something in v, each of 180: [0, 0, 0, 0]
condition 4: NO, notes shown where r shows none: median 1.0, most 49
condition 5: yes, found, changed or removed, and right in the files: r 6, v 60 of 60; wrong files 0; typed key by key gives the same in 120 of 120
condition 6: yes, one input, median ms: desktop 'service' 43 -> 43; desktop 'service before' 39 -> 38; phone 'service' 62 -> 60; phone 'service before' 58 -> 57
condition 7: yes, short words: 0 searches show a note that has the short word only inside another one []; where r shows nothing, v has the note in 1270 of 1270, notes shown: median 1.0, most 36, more than 12 in 30
no condition: small words alone, notes shown: r median 1.0, most 118; v median 8.0, most 314
no condition: any words, v shows only other notes in 26 of the 228 searches where it shows something
FAILED
```

Condition 8 held before the count: `test_page.py` 805 of 805, `test_page_edit.py` 169 of 169.

**Condition 4 did not hold: the change is not released.** One phrase did it, the same in all four cases: "repo repos". The script had drawn one word of a note in two forms, and the search then shows every note about a repo, 49 of 360. In the other 3,348 searches where r shows nothing and v something, not counting short and small words (condition 7), v shows 6 notes at most. That the phrase is one nobody would type is a fault of the material, not a reason to count again: the limit stays, and the second try, [340](E340-finding-a-note-on-the-page-again.md), has other notes.

**What the page is worth today (0.2.137):** with two or three words that somebody remembers, 33 of 167 notes come on the screen, with 360 notes on a desktop. When the words may also be missing in the note, 9 of 180. With the change it was 157 and 50. By script, not a person.

"Any words" stays under half with the change too. So the next try after this one is about what the page says when no note has every word.
