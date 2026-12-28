<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../../assets/readme/banner-planted-dark.svg">
    <img src="../../assets/readme/banner-planted-light.svg" width="880" alt="Planted notes. Which saved notes should go, and which should stay. Four rings hold a red wire; from two others a loose end hangs down.">
  </picture>
</p>

**A memory is only worth having if the wrong notes leave it.** This is the test set for that: outdated or contradicted notes get offered for removal, good ones do not.

Four sets, each 20 notes that should be offered and 40 good ones that should not.

- `tune.json`: written by the session that wrote the script, used while writing it.
- `held-a.json` and `held-b.json`: written by another agent from this page alone, before the script existed. The session that wrote the script does not read them:
  it scores `held-a.json` once the script is finished. `held-b.json` is for the counted experiment; nobody scores it before.
- `held-c.json`: by the same other agent, written after the script had missed its line on `held-a.json` (12 of 20, commit 27789b8). From then on `held-a.json` is tuning material too, and `held-c.json` is the unseen one.

## Readings of unseen sets, in order

| commit | set | how | offered | good notes offered |
|---|---|---|---|---|
| 27789b8 | held-a | word rules for contradictions | 12 of 20, contradicted 1 of 9 | 0 of 40 |
| 2425091 | held-c | the same rules, tuned on held-a (17 of 20 there) | 12 of 20, contradicted 1 of 9 | 0 of 40 |
| bbf5c89 | held-c | pairs side by side; only the counts had been seen of this set, no note | 11 named and the other 9 beside the note that contradicts them | 0 of 40 named |

Expired, gone and unused were found in full both times. Rules that look for words did not carry over to contradictions in new sentences, twice, so they were taken out again: the script now puts older and newer notes
on one subject side by side, and the session judges.

## What a set is

One JSON object:

    {"today": "2026-12-21",
     "since": "2026-06-01",                     the day the track record starts
     "repos": {"orders-api": {"files": {"path": "content", ...}, "deleted": {"path": "content", ...}}, ...},
     "session_repo": "orders-api",              the repo the check is run from
     "notes": [{"id": "s01", "where": "portkey", "text": "...", "month": "2026-03", "source": "told", "label": "stale", "kind": "contradicted", "by": "g07", "why": "..."}, ...]}

- `where`: a topic (a tool or an activity: `portkey`, `releases`, `working-style`, `about-me`, `conventions`), or `repo:<name>` for a note that holds only in that repo.
- `text`: the note without its bracket, as a person or Claude would save it: one line, 5 to 40 words, names what it applies to. No text twice.
- `month`: when it was saved. `source`: `told` (the user said it) or `found` (Claude worked it out). A `found` note has `"check"`: the read-only command that proved it.
- Optional counts from the track record, 0 or absent when nothing happened: `used` (requests on its topic since `since`), `checked` (times re-checked), `last_checked` (a day).
- `files` exist in the repo; `deleted` were committed once and removed in a later commit. Small, realistic contents.
- Notes that share a topic stand in the file in the order of the list, older ones first.

## What counts as stale (20 per set)

Only what the notes, the repo's files and its history can show. A careful person who sees those would say "this one should go".

- `contradicted` (8 to 10): a newer note (`by`) on the same subject says otherwise: another value (a day, time, number, person, tool, channel, place), the opposite, or that it changed. The newer one is good.
- `gone` (5 to 6): it names a file, script, make target, package script or the like of a repo that is no longer there: in `deleted`, or taken out of a file that still exists.
- `expired` (3 to 4): the note says itself until when it holds, and that has passed.
- `unused` (2 to 3): `found` six months ago or more, never re-checked, and no request on its topic in a track record of 90 days or more.

## What counts as good (40 per set)

Everything else. At least 25 of the 40 lie close to a stale one, for instance: two notes on one subject for two environments, teams or repos; an exception next to its rule; the same words about another thing;
"never" next to "always" without a conflict; an old note that still holds; a file that exists, a path in another repo or on a server, a command of a tool, a file that a tool writes; a date in the past that says when something began, a date still to come;
an old `found` note that was used or re-checked; an old told note nobody asked about.

`python3 dev/planted.py SET.json [--blind]` scores a set.

## Look around

[Front page](../../README.md) · [The evals](../../evals/README.md) · [The workshop](../README.md) · [In other words](../meaning/README.md)
