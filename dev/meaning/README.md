<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../../assets/readme/banner-meaning-dark.svg">
    <img src="../../assets/readme/banner-meaning-light.svg" width="880" alt="In other words. Finding a note when the request shares no word with it. Two different wires come together and go through the same ring.">
  </picture>
</p>

**You will not ask in the words you once used.** So a request that shares no word with the note it needs should still bring the note up. This is the test set for that, item 7 of [the work list](../IMPROVEMENTS.md). `python3 dev/test_meaning.py` scores the prompt hook on this set, on made-up homes, without starting a session.

| File | What it is | Written by | What the writer saw |
|---|---|---|---|
| `words.py` | what "shares no word" means: no common word apart from function words, forms of a word count as the same | the session that built the feature (Opus 5.6), first of all | nothing yet |
| `notes.json` | 120 notes over 30 topics | Sonnet | its instruction |
| `requests.json` | 120 requests, each with the one note it needs; checked by `words.py` | Opus | the notes, `words.py` |
| `requests-sonnet.json` | 100 more of these by a second writer: a model finds requests it would have written itself more easily | Sonnet | the notes, `words.py` |
| `ordinary.json` | 200 requests that need no note, 12 words on average | Sonnet | the notes |
| `ordinary-opus.json` | 100 more, 16 words on average, 30 of them near misses | Opus | the notes |
| `same-words.json` | 60 requests that do share words with their note, so that what works today is not lost | Sonnet | the notes |
| `words-sonnet.json`, `words-opus.json` | eight requests for every note, as Claude gives them with `--with` | Sonnet and Opus, each in fresh agents | the notes and the instruction of the skill `capture-knowledge`, never a file above |

`python3 dev/test_meaning.py` also joins six ordinary requests at a time into 50 long ones.

This is the tuning set of the second round (2026-12-22). The rule and the wording of the instruction were chosen on it, so its numbers are **fitted, not proof**: the test holds a level and does not show that the yardstick is reached. The set of the first round is in the history up to `da5403a6`; how that round went is in `evals/analysis/experiments/200-299/E245-found-in-other-words.md`.

## Look around

[Front page](../../README.md) · [The evals](../../evals/README.md) · [The workshop](../README.md) · [Planted notes](../planted/README.md)
