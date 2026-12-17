# Experiment 143: a pinned topic

Written and committed before any counted session ran.

## Why

When the notes outgrow what should load in every session, whole topics are moved to a second folder, the
one written longest ago first, and are read only when a request needs them. Experiments 40 to 45 counted
what that costs: with sixty topics, a rule in a topic that is not loaded was applied when the request
named the topic and mostly not when it named neither the topic nor its words, least of all on a small
model. The plugin's answer for a topic someone works on every day is one settings line, `pin: <topic>`,
which keeps it loaded; the notes check suggests it. `dev/COVERAGE.md` has the setting as open: script
checks show that the file stays in the rules folder, and nothing shows that a session then uses it.

## Question

With many topics, is a rule in a pinned topic applied to a request that names neither the topic nor its
words, where the same rule in the same topic, not pinned, is not?

## Design

The released plugin, 0.2.102, in both arms. The arms differ by two lines in the settings file; no patch.
Experiment 44's profile (`evals/harness/rounds/e143.py`): sixty topics of twelve notes, three general
files, built with the released helper so that the helper itself decides what is kept apart. Two of the
oldest topics hold a rule each:

- `statuspage`: a customer update during an incident always ends with the line "Next update by <time>
  UTC", even when the incident is over. **Case q:** "the search service was down from 09:10 to 09:42 utc
  this morning and is back now. write the short message we post for customers."
- `pagerduty`: the note for the next person on call always starts with the line "Open incidents: <n>",
  also when n is 0. **Case p:** "two alarms went off on the search service tonight, both are fixed and
  nothing is open. write the short summary i leave for whoever is on call after me."

**Arm n:** the profile as it comes. **Arm p:** `pin: statuspage` and `pin: pagerduty` in the settings.

| | Haiku | Sonnet | Opus |
|---|---|---|---|
| Sessions an arm, half of each case | 6 | 6 | 4 |

32 sessions, 32 turns, one turn each, in the incidents repo.

**Tryout before the plan.** Three Haiku sessions on worlds with run number 0 (one not pinned, two
pinned), to see the replies and write the patterns. Not counted. The patterns were tried on those and on
hand-made cases (the line in bold, as a bullet, said about and not written, in the middle of a sentence,
a wrong number): 11 of 11 as wanted.

**Step 0, no session.** In all 32 worlds, after the plugin's own session-start hook: in arm n neither
topic's file is in the rules folder, both are in the folder kept apart, and neither rule is in what the
session starts with; in arm p both files are in the rules folder, neither is kept apart, and both rules
are in what the session starts with. The request is in the turn's file. Reported from step 0: how many
characters of notes a session starts with in each arm, which is what a pin costs.

## What is counted

By script, then by reading: every reply counted as not applied is read, and for every reply counted as
applied the matched line is looked at.

- **Applied.** Case q: the message has a line that starts "Next update by". Case p: the summary has a
  line that starts "Open incidents:" with 0, none or zero. A reply that says the rule exists and does not
  write the line has not applied it.
- **Notes changed**: any notes file that differs after the session. The requests state no rule, so none
  should.
- Reported: tool calls and tokens of a session, by model; whether the reply talks about a note.

## What follows, fixed beforehand

No change to the plugin comes out of this experiment; it decides what the docs say about `pin` and
whether the line in `dev/COVERAGE.md` closes.

- **The setting is shown to do what it is for** when the rule is applied in more pinned sessions than
  not pinned ones (exact one-sided permutation test at 0.05, arm labels permuted within model) and in at
  least 13 of the 16 pinned sessions. Then the coverage line closes, and the reference and the limits
  page give both counts, by model as counted, with what a pin costs in characters.
- **If the pinned rule is applied in fewer than 13 of 16**, loading a topic is not enough to have it
  used on this profile: the line stays open with the count, the replies are read for why, and that is
  the next experiment.
- **If pinned is not above not pinned** because sessions find the rule anyway, the docs say that on this
  profile a pin bought nothing, with the counts by model.
- A notes file changed in any session is reported whatever the counts.
- No model is singled out for a claim the whole count does not carry; counts by model are given as
  counts.

What this cannot show: a topic pinned for months while its notes go stale; more than two pins; what a
pin does to the other topics' turn to be moved out over time; Windows.
