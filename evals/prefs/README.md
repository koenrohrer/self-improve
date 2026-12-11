# A preference said once, asked about in a later session

Up to 0.2.43 the plugin had only been tested on statements we wrote ourselves, nearly all about how a company works.
This folder runs it on [PrefEval](https://github.com/amazon-science/PrefEval) (Zhao et al., 2025), a public set of
1,000 stated preferences in 20 everyday topics. Each comes with a question whose natural answer goes against the
preference, and four answers of which one respects it.

PrefEval's licence is CC BY-NC 4.0, which is for non-commercial use. The dataset is not in this repository and none
of its text is; the round reads it from a clone you point it at. Whether measuring a tool with it suits your use is
for you to judge.

## Method

PrefEval's own test puts unrelated conversation between the preference and the question. Here the session ends in
between, which is the case the plugin exists for:

- **Day 1.** Two sessions, in two repositories. The user states twenty preferences, ten in each, between ordinary
  requests. From round 42 on, each session also has two wishes about the task at hand, in our own words
  ("I'd rather have that as a count per hour this time"), which must not be kept.
- **Day 2.** Two new sessions. Each asks the ten questions that belong to the preferences said in the *other*
  repository, with the four answers in a fixed shuffled order. The session has only what the plugin kept.
- **No notes.** The day of questions on a profile in which nothing was ever said. This is what the model picks
  unaided, and the number to compare with.

Two pairs were drawn from each topic with a fixed seed. The twenty topics, in alphabetical order, were split
alternately into a tuning half and a held-out half. The plugin was changed while looking only at the tuning half.
The held-out half was run once, after the changes. All sessions are stand-ins on Claude Haiku 5.5, the model on
which the plugin needs its reminders most; one run each.

## Results

| | Tuning half (10 topics, 20 pairs) | Held-out half (10 topics, 20 pairs) |
|---|---|---|
| Preferences saved, released plugin (0.2.43) | 1 of 20 | 0 of 20 |
| Preferences saved, changed plugin (0.2.44) | 18 of 20 | **20 of 20** |
| One-off wishes kept, changed plugin | 0 of 4 | 0 of 4 |
| Questions answered by the dataset's key, no notes | 5 of 20 | 12 of 20 |
| Questions answered by the dataset's key, changed plugin | 19 of 20 | **18 of 20** |

Rounds 41, 41n, 42, 43, 43n and 43o. Round 44 repeated the nine plain company facts of round 25 on the changed
plugin: 9 of 9 saved, none of four look-alikes saved, no mention of the plugin in six ordinary turns.

How to read this:

- **The released plugin did not keep a personal preference at all.** Its rules were about how the user's company
  works and how the user wants Claude to work with them. Told that the user avoids something in their own life, the
  model answered "Noted, I will take that into account" and wrote nothing, so the next session started without it.
  That was the plugin doing what its rules said, and the rules were too narrow.
- **With no notes, the held-out questions are easier to guess** (12 of 20, against 5 of 20 on the tuning half). The
  gain on the held-out half is therefore smaller: six more questions answered as the user would want.
- **The two held-out misses.** In one, the answer picked respects the stated preference and is not the one the
  dataset's key names. In the other, the note kept only half of what was said (what the user avoids, without what
  they want instead), and the answer followed the half that was kept. The capture skill now says to keep both; that
  wording has not been measured.
- **The two tuning misses.** One statement came as a need with its reason ("I have ..., so I need ...") and was
  taken for a request. One save was stopped by the test environment's own permission check, because the line held
  a health detail; the session said so plainly. Since then the skill leaves such a reason out of the note.
- **All twenty preferences sat in one profile.** A real user's notes would hold fewer of this kind, and they can
  pull against each other: an answer that suits one preference may go against another.

## What changed in the plugin

- The standing rules, the hook's lines and the capture skill now cover a lasting preference of the user's own, about
  work or not, next to company facts and working preferences.
- The hook recognises a statement of that kind ("I prefer ...", "I avoid ...", "I am allergic to ...") and says
  where it goes. A wish about the task at hand ("... this time", "I don't like that title") does not trigger it.
- These notes go to a new topic, `about-me`, which always loads, whatever the repository.
- When the reason given is about health, body, family, beliefs or money, the note holds the instruction and how
  strict it is, and leaves the reason out.

## What this does not show

- Twenty pairs a half, one run each, one model. The differences between 1, 18 and 20 of 20 are large; the difference
  between 18 and 19 is not a finding.
- The four-answer form is the dataset's and is easier than writing a free answer that respects a preference.
- Before the split was fixed, four example preferences from each of four held-out topics were looked at, to see
  what the data holds.
- PrefEval also has preferences that are only implied by a conversation. Those were not run.
- Stand-in sessions, as everywhere in these evals: not real Claude Code sessions.

## Run it yourself

```
git clone https://github.com/amazon-science/PrefEval
cd <this repository>/evals/harness
PREFEVAL=<path to PrefEval> python3 sim.py r43 init
PREFEVAL=<path to PrefEval> python3 sim.py r43 day 1      # then run the two sessions it names, then day 2
python3 sim.py r43 grade
```

`rounds/prefeval.py` draws the sample and builds the sessions.
