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
2. After that the whole set was used to choose a second rule (commit `f4cd981`): 66 found with Sonnet's words and 70 with Opus's, 1 without; but 20 and 15 ordinary requests of 100 named a note, 9 without.
3. A second set, `dev/drafts/meaning/set/`, was made after that commit in the same way by new agents, with words by Haiku too. It has not been scored; it is for the counted experiment (`dev/drafts/meaning/plan.md`).
4. The rule that is there now was chosen after that, again on this set only: a topic's bare name is no longer enough. 66 and 70 found, 16 and 8 ordinary requests.
5. On 2026-12-22 a stricter version was looked for, on this set too: four points instead of three (the fuller rule of 4 is `evals/analysis/experiments/200-299/E245-fuller.patch`). 35 and 48 found, 6 and 4 ordinary requests. This is the rule in the script now (experiment 245).

The commits named here are on the branch `side/find-by-meaning`. The numbers of 2 and 4 are **fitted, not proof**: `dev/test_meaning.py` holds a level and does not show that the yardstick is reached.
