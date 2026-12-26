# Experiment 340: the search on the notes page, second attempt

**Written on 2026-12-25, before its count. A declared second attempt of [experiment 330](plan.md)**, which holds the question, the change, the kinds of phrases and what a script cannot show. By script, no session with a model.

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
