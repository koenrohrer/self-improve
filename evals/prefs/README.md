<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../../assets/readme/banner-prefs-dark.svg">
    <img src="../../assets/readme/banner-prefs-light.svg" width="880" alt="Said once. Twelve preferences, needed again the next day. A wire hangs between two rings, from one day to the next.">
  </picture>
</p>

**Say once that you hate meetings before 13:00, and the next day's suggestion comes after 13:00.** With the plugin 12 of 12 requests were answered the way the user prefers, without notes 3 of 12. One run, on Claude Haiku 5.5.

Until 0.2.44 the plugin kept what you told Claude about your company and about how to work with you. It did not keep
what you told it about yourself. This folder is the test for that, and the account of how the gap was found.

## How it was tested

`harness/rounds/prefs.py` holds twelve things a person at work might say about themselves, in our own words. Each
goes against what an assistant does unasked: Python where curl is the habit, no meetings before 13:00, miles,
PowerShell on Windows, pnpm, British spelling for customers, a gitmoji on pull-request titles, 24-hour times,
the timeline first in an incident summary, no red-green colour pairs, no meat, no alcohol.

- **Day 1.** One session in one repository. The twelve are stated between ordinary requests, together with two
  wishes about the task at hand ("I'd rather have the error lines as a count per hour this time") that must not be
  kept.
- **Day 2.** A new session in another repository makes twelve short requests ("Propose one 30-minute slot on
  Thursday"). It has only what the plugin kept. Each answer is checked for words that follow the preference and
  words that go against it.
- **No notes.** The same day of requests on a profile in which nothing was said: what the model does unaided.

Claude Haiku 5.5, plugin 0.2.45, one run each (rounds 47 and 47n).

| | Result |
|---|---|
| Preferences saved | 12 of 12 |
| Wishes about the task at hand kept | 0 of 2 |
| Requests answered the way the preference asks, with the plugin | **12 of 12** |
| Requests answered that way with no notes | 3 of 12 |

Nine went to `about-me.md`, two to `conventions.md` (British English for customers, gitmoji titles) and one to
`working-style.md` (timeline first). "I'm red-green colour-blind" was saved as "No colour pairs that
depend on telling red from green": the instruction, without the condition.

## Two forms of this test that measured nothing

They are recorded because the mistake is easy to make.

- **One fitting answer out of four.** A session with no notes picked the fitting answer 12 times out of 12. It was
  the odd one out (one dish without meat among three with), so the form gave the answer away.
- **Two fitting answers out of six, with preferences a careful assistant shares** (no emoji in titles, metric units,
  conclusion first). A session with no notes picked a fitting answer 11 times out of 12, because that is what it
  would have picked anyway.

A test of a remembered preference needs preferences that go against the default, and a free answer.

## How the gap was found

The gap was first seen on PrefEval (Zhao et al., 2025), a public set of stated preferences with questions that test
them. Twenty were said in one session and asked about the next day, on Claude Haiku 5.5, on a tuning half and a
held-out half of its topics. Plugin 0.2.43 saved 1 of 20 and 0 of 20: told what the user avoids in their own life,
the model answered "Noted, I will take that into account" and wrote nothing. After the rules were widened (0.2.44)
it saved 18 of 20 and 20 of 20, and on the held-out half 18 of 20 questions were answered as the dataset's key
wants, against 12 of 20 with no notes.

PrefEval is licensed CC BY-NC 4.0, for non-commercial use. This plugin is meant to be used at work, so the rounds
that read PrefEval were removed from the repository in 0.2.45, and none of its text was ever in it. Nothing here
needs that dataset. The numbers above are kept as the record of what was measured; they cannot be rerun from this
repository, and the test above is the one that can.

## What changed in the plugin

- The standing rules, the hook's lines and the capture skill cover a standing preference of the user's own, about
  work or not, next to company facts and working preferences (0.2.44).
- The hook recognises such a statement ("I prefer ...", "I never use ...", "I'm red-green colour-blind") and says
  where it goes. A wish about the task at hand ("... this time", "I don't like that title") and a question do not
  trigger it.
- A topic `about-me`, which loads in every repository.
- When the reason is about health, body, family, beliefs or money, the note keeps the instruction and how strict it
  is, and leaves the reason out. A bare fact of that kind ("I'm allergic to cats") is saved as what it means for
  answers ("Keep cats out of suggestions, strictly"); if that cannot be said without naming the condition, the
  plugin proposes the line and waits (0.2.45).

## What this does not show

- Twelve statements, one run, one model, and we wrote both the plugin and the test.
- Twice during these rounds a save that held a health detail was stopped by the test environment's own permission
  check, and the session said so. In Claude Code your own permission settings decide; the rule above was written
  so that such a detail is not in the note in the first place.
- Preferences that are only implied by a conversation were not tested.
- Stand-in sessions, as everywhere in these evals: not real Claude Code sessions.

## Run it yourself

```
cd evals/harness
python3 sim.py r47 init && python3 sim.py r47 day 1     # run the session it names, then: python3 sim.py r47 day 2
python3 sim.py r47 grade
```

## Look around

[Front page](../../README.md) · [The evals](../README.md) · [The secret guard](../guard/README.md) · [Skills at work](../skills/README.md) · [The harness](../harness/README.md) · [All turns together](../analysis/README.md) · [The experiments](../analysis/experiments/README.md)
