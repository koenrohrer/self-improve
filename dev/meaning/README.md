# The test set for finding notes by meaning

Item 7 of `dev/IMPROVEMENTS.md`: a request that shares no word with the note it needs should still bring the note up. `python3 dev/test_meaning.py` scores the prompt hook on this set, on made-up homes, without starting a session.

| File | What it is | Written by | What the writer saw |
|---|---|---|---|
| `words.py` | what "shares no word" means: no common word apart from function words, forms of a word count as the same | the session that built the feature (Opus 5.6), first of all | nothing yet |
| `notes.json` | 120 notes over 30 topics | Sonnet | its instruction |
| `requests.json` | 100 requests, each with the one note it needs; checked by `words.py` | Opus | the notes, `words.py` |
| `ordinary.json` | 100 requests that need no note: 60 everyday ones, 40 that use words of a topic in another sense | Sonnet | the notes |
| `same-words.json` | 60 requests that do share words with their note, so that what works today is not lost | Sonnet | the notes |
| `split.json` | 15 topics to tune on, 15 held back; a seeded shuffle (7) | the building session | made before it read a request |
| `words-sonnet.json`, `words-opus.json` | the related words for every note | Sonnet and Opus, each in fresh agents | the notes and the instruction of the skill `capture-knowledge`, never a request |

Everything was written on 2026-12-21, in this order: `words.py`, notes, requests and ordinary requests, split, related words, `same-words.json` (added while tuning). For the 15 topics to tune on, the related words were written again after each change of the instruction.

## What came out, in order

1. The first version was frozen in commit `0fa1d78` and then scored on the held half. It had to find 70% there with the words of each writer and name no more wrong notes than without the words. It **missed**: 63% with Sonnet's words, 75% with Opus's, and more ordinary requests named a note (11 and 9 of 50, against 5).
2. After that the whole set was used to choose the rule that is there now (commit `f4cd981`). Its numbers on this set (66 of 100 found with Sonnet's words, 70 with Opus's, 1 without) are therefore **fitted, not proof**.
3. A second set, `dev/drafts/meaning/`, was made after that commit in the same way by new agents. Its related words are by Sonnet, Opus and Haiku. Nobody has scored it; it is for the counted experiment (`dev/drafts/meaning-plan.md`).

So `dev/test_meaning.py` in the workflow holds a level. It does not show that the yardstick is reached.
