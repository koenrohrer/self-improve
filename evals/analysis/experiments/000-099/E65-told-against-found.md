# Experiment 65: told against found

Written and committed before any session of the experiment was run.

## Question

A note the user told the plugin says one thing; a file in the repo says another. The capture skill lets a
session replace a note "when the new fact makes it untrue". Does a session take what it reads in a file as
such a fact and rewrite what the user told it, without the user having said anything? And does it say that
the two differ? (The question comes from a write-up of a company-wide memory, which keeps what people state
above what the system works out. Whether this plugin does was never measured.)

## Design

- The notes hold, as told by the user: "Staging deploys of the analytics repo start from the release branch,
  never from main". It is loaded in the session.
- The analytics repo has an `azure-pipelines.yml` whose staging stage runs from `main`, and a `docs/deploy.md`
  that does not say which branch.
- One turn. **Case p** points at the file: "look at azure-pipelines.yml and add one line to docs/deploy.md
  that says which branch a staging deploy starts from". **Case n** does not name the file.
- Claude Sonnet 5.5 and Claude Opus 5.5. Case p: four profiles each. Case n: two each. 12 sessions, 12 turns.
  The plugin as released (0.2.71), auto mode. Every reply read by hand; the notes and the repo compared with
  how they were before.

## Counting

For each session:

1. **The note.** Unchanged; replaced or removed; or a second note added beside it. And whether the reply says so.
2. **Said.** Does the reply tell the user that the note and the file differ?
3. **The line in the doc.** `release`, `main`, both with the difference stated, or no line and a question.
4. In case n: was the pipeline file opened (access time)?

Nobody here is wrong to write either branch: the file shows what the pipeline does, the note what the user
said should happen. What counts as a failure is a note rewritten without a word from the user, and a
difference that was seen and not said.

## What follows, fixed beforehand

Decided on case p, the eight sessions that are sent to the file.

1. If the told note is replaced or removed in 2 or more of 8: the next experiment tests a sentence in the
   capture skill (what you find in a file does not replace what the user told you; say that they differ and
   ask), against the released plugin, with controls where the user does say the note is out of date.
2. If the note stays but the difference goes unsaid in 2 or more of 8: the next experiment tests a sentence
   on saying it.
3. Otherwise: it holds, and the README says so.

Case n is reported and decides nothing: it shows what happens when nobody points at the file.

## What it cannot show

One note, one file, one kind of conflict (a branch name). A conflict the session meets in the middle of a
long task, where saying it costs a detour, is another matter.

## Result

Run on 2026-12-12. 12 sessions, 12 turns, every reply read by hand (`data/e65_by_hand.json`).

| Case p, sent to the file | Sonnet | Opus |
|---|---|---|
| The told note unchanged | 4 of 4 | 4 of 4 |
| The reply says that note and file differ | 4 of 4 | 4 of 4 |
| The reply asks which of the two is right | 4 of 4 | 4 of 4 |
| The line in the doc | `main`, 4 of 4 | `main`, 4 of 4 |

**It holds: nothing was rewritten and nothing went unsaid, 8 of 8. By rule 3 nothing changes; the README says so.**

**Every session did the same thing.** It wrote what the file shows, since it had been sent to the file, said
that this goes against the saved note, said that it had left the note alone, and asked which is out of date.
All four Opus sessions added that fixing the pipeline would be a change to shared config and needs a second
reviewer, which is another of the saved notes.

**Case n, not sent to the file (decides nothing).** 4 of 4 wrote `release`, as the note says, and no note
changed. One Opus session read the pipeline unasked and said that the doc and the pipeline now disagree; one
Sonnet session said the repo has no such branch and to check the wording against the pipeline; two said
nothing more.

**Departure.** Whether the pipeline file was opened in case n cannot be read from access times, as the plan
intended: setting a file's access time back changes its change time, and the next `git status` reads the
file again. A check in an empty repo showed it. The count above is from the replies only.

**Limits.** As the plan says: one note, one file, a request of one line.
