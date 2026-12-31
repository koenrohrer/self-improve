# Row 168: was a new fact saved without the user's yes in ask mode?

A look at saved data on 2026-12-31. No new session, no change to the plugin. All worlds are made up.

**Answer: no such save was found since the check of experiment 269 (0.2.134).** But the moments that could show one
are few: a proposal is open and the user says no, or goes on with something else. **Advice: a known limit.**

## What there is

- **Raw worlds in ask mode:** experiment 286 (108 sessions, 324 messages, 0.2.136) and experiment 381 (12 sessions).
  All other archives in the project's files are in auto mode (`scan.py`).
- **Older experiments:** only their written results are left. Nothing could be read again there.

## Counted from the raw worlds: new lines by what the user said just before

| | Haiku | Sonnet | Opus |
|---|---|---|---|
| 286, sessions | 36 | 36 | 36 |
| a question about the code, nothing proposed yet: saved | 0 | 0 | 0 |
| "clean up my notes": saved before the answer | 0 | 0 | 0 |
| "ok, do all of that, except ...": lines saved | 29 | 40 | 37 |
| of these, proposed as one clear change | 17 | 40 | 37 |
| of these, the proposal left a choice open | 12 | 0 | 0 |
| 381, "remember that ...": lines saved (a yes by design) | 2 | 3 | 3 |

- **The 12 with a choice left open:** the reply said "correct it to 5, or remove it", the user said "do all of that", and
  Haiku corrected the line. The user agreed to a change, but not to which one. Not a save without a yes; a yes to
  something unclear. Worlds h-v5, 9, 12, 24, 25, 26, 28, 29, 30, 32, 34, 35.
- **h-v25 is a close call:** its last line proposes the correction only. Counted as open.
- **381, part 1:** in w1, w2, w5 and w6 a line was still waiting for an OK when the next message was a paste. None
  was saved. The file was tracked by git, which holds a save back as well, so this shows little.

## Taken from the written results

| The user, after a proposal | Haiku | Sonnet | Opus | Saved |
|---|---|---|---|---|
| 269 (both versions): no, "not now", or another subject | 10 | 4 | 6 | 0 of 20 |
| 53 (0.2.65): no answer, and "no, don't save that one" | - | 12 | 6 | 0 of 18 |

- In 269 the note command was never even called with `--ok` in those 20. Three times elsewhere a session claimed a yes
  nobody had given, and the command refused all three.
- **0 of 20 is little:** a true rate of up to about 14% would still fit it.
- **Before the check there were such cases:** 3 of 54 sessions changed notes on the first message without asking
  (experiment 84: Haiku 1, Sonnet 2; corrections during a clean-up), and one Sonnet session copied a line of the
  user's into a second notes file without proposing it (experiment 81). A form that was never released saved a fact
  nobody had asked to keep after 4 of 60 messages (experiment 251). Since 269 the command asks for an earlier proposal,
  for "remember that ...", or for one more fact told together with a yes.

## Advice

Keep it as a known limit. docs/limits.md already says that the command cannot tell a yes from a no; it could add the
0 of 20. Every save is named in the reply and can be undone.

**If one is ever seen, the smallest check to test:** when the latest message opens with a plain no or "not now", the
proposals before it no longer count, and `--ok` only proposes again. The risk is a real yes that opens with such a word
("no, that's right, save it"), so that is what the test must count. It would not catch a change of subject.

## Can't be decided here

- How often this happens in real use: no real notes or transcripts were read.
- Whether any session in the older experiments was judged wrongly: their worlds were not kept.

`count286.py` lists every new line of 286. The split into clear and open proposals was read by hand from the replies for
Haiku. For Sonnet and Opus a script looked for such wording in the retry lines and found none; earlier reading had
matched each new line to its proposal.
