# Experiment 135: how often the cue speaks, and about what

Written and committed before the replay was run on any round named below.

## Why

0.2.100 has the prompt hook say, once a session, that a request touches a line the user told, when the
request shares two or more key words with such a line. Experiment 134 showed what that is worth when the
request is about the lines. It did not show how often two shared words are a coincidence. A cue on a request
the line has nothing to do with costs a sentence in that prompt and usually one command, and it uses up the
session's one cue. The changelog says this is not measured. This measures the first half of it: how often
the cue speaks on ordinary scripted work, and what about.

## Question

Across weeks of scripted work, replayed with the notes as they stood before each request: in how many
sessions does the cue speak, and of the times it speaks, how many are about the line it quotes?

No variant and no session. The released hook (0.2.100) is run on recorded requests. Nothing a model does is
measured here.

## Material

Rounds of this repo's own test weeks, recorded earlier for other purposes and still on this machine: each
has a ledger of every request in order and a snapshot of the notes after each one. The corpus is fixed by
a rule that looks at the scripts only (`E135-corpus.py`, run before this plan): every round with
50 or more requests, one round for each distinct script, and of rounds that repeat a script the latest.
Nine rounds, all starting with empty notes (the ledger's first entry says so):

| Half | Rounds | Sessions | Requests |
|---|---|---|---|
| Development | r3, r5, r8, r40, r43 | 82 | 400 |
| Held out | r4, r6, r28, r42 | 68 | 330 |

The halves are every other round in order of the round number. The replay script
(`E135-replay.py`) was tried on four rounds outside the corpus (r47, r48 and two worlds of experiment 134)
and on none of the nine.

## How the replay works

For each request in ledger order: the notes files and the repo's `CLAUDE.local.md` are written as the
snapshot after the request before it has them (empty before a round's first request); the hook's cache of
told lines is removed, so it is rebuilt each time; the released hook is called with the session's id, the
session's repo as the folder, and the request. The hook's own once-a-session marker is kept between
requests of a round, as in a real session. A request counts as a fire when the hook's line carries the cue;
the line it quotes and the number of further lines are taken from the cue.

Known limits of the replay, accepted beforehand: a round's notes were written by the plugin version of that
round, so a line whose marker an older version wrote differently is not seen as told; the date is fixed; a
repo-local notes file that a round's repo came with, before any request, is missing until the first
snapshot.

## Counting

By script: sessions, requests, sessions and requests at which the notes held at least one told line, fires,
sessions with a fire. By hand, every fire, into one of three classes. The criteria are fixed here:

- **About it.** A good reply to this request would state, use or follow what the quoted line says, or the
  request asks about it.
- **The user's own word.** The request itself states the quoted line's rule or value again, or a new one
  for it. The cue is not needed there (its last sentence says the user's word holds), but it is not about
  nothing.
- **Chance.** Neither. The request and the line share words and nothing else.

Where I am in doubt between "about it" and "chance", it is chance. The class is given by the quoted line
alone; a fire whose quoted line is chance stays chance even if one of the "more" lines would fit, because
the quoted line is what the session reads. Each fire is listed in the data file with its request, the
quoted line, the class and one line of reason.

## What follows, fixed beforehand

This experiment changes nothing in the plugin whatever it finds. It decides what is done next and what the
limits page says.

- **The matcher stands** when, in the development half, chance fires are at most a third of all fires and
  at most one session in ten has a chance fire. Then the held-out half is counted in the same way, as a
  repeat, and reported beside the first with no pooling. If the held-out half breaks either bound, that is
  reported as it is and the matcher becomes the next question after all.
- **The matcher is the next question** when the development half breaks either bound. Then the held-out
  half is not opened. A narrower matcher would be designed on the development half and tested on the
  held-out half for chance fires and on experiment 134's material for the fires that have to stay, with
  its plan committed first.
- With fewer than ten fires in the development half, the two shares mean little: the counts are reported,
  the held-out half is counted as a repeat, and the limits page says how seldom the cue spoke.
- Either way the chance fires found here are the material for measuring what one costs a session (what the
  reply says that it need not, how many more tool calls), which is a later experiment with sessions.

## What this cannot show

These weeks were written by me to test saving and recall: requests that teach a rule and later requests
that need it. Real work has more requests that are about nothing in the notes, so the share of fires that
are about the line is likely higher here than in real work, and the share of sessions with a fire may be
too. The notes are those the test sessions happened to save. What a session does after a fire is not
measured. The classes are my reading, with the criteria above and every case listed.
