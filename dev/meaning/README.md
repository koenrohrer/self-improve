# The test set for finding notes by meaning

Item 7 of `dev/IMPROVEMENTS.md`: a request that shares no word with the note it needs should still bring the note up. `python3 dev/test_meaning.py` scores the prompt hook on this set, on made-up homes, without starting a session.

| File | What it is | Written by | What the writer saw |
|---|---|---|---|
| `words.py` | what "shares no word" means: no common word apart from function words, forms of a word count as the same | the session that built the feature (Opus 5.6), first of all | nothing yet |
| `notes.json` | 120 notes over 30 topics | Sonnet | its instruction |
| `requests.json` | 100 requests, each with the one note it needs; checked by `words.py` | Opus | the notes, `words.py` |
| `requests-sonnet.json` | 100 more of these by a second writer: a model finds requests it would have written itself more easily | Sonnet | the notes, `words.py` |
| `ordinary.json` | 100 requests that need no note, 12 words on average | Sonnet | the notes |
| `ordinary-opus.json` | 100 more, 16 words on average, 30 of them near misses | Opus | the notes |
| `same-words.json` | 60 requests that do share words with their note, so that what works today is not lost | Sonnet | the notes |
| `words-sonnet.json`, `words-opus.json` | twelve requests for every note, as Claude gives them with `--with` | Sonnet and Opus, each in fresh agents | the notes and the instruction of the skill `capture-knowledge`, never a file above |

`python3 dev/test_meaning.py` also joins six ordinary requests at a time into 100 long ones.

This is the set the third round worked on (2026-12-23). The rule was chosen on it and on the sets before it, and the wording of the instruction too, so its numbers are **fitted, not proof**: the test holds a level and does not show that the yardstick is reached. The sets before it are in the history: that of the first round up to `da5403a6`, that of the second up to `ddf8f833`; how the rounds went is in `evals/analysis/experiments/200-299/`, E245 and E262, and in `dev/drafts/meaning-4/plan.md`.
