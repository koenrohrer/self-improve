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

## Result

Run on 2026-12-16 (UTC). No session. The development half only (`data/e135_fires.json`).

**What went wrong first.** The replay script committed with the plan took each snapshot up where the request
stood in the ledger. Sessions of one day ran side by side, so a snapshot taken when one turn ended already
held what another turn had saved, and 15 requests found a line in the notes that their own turn, or a turn
still running, was about to save. I saw it on reading the first output (54 fires, many on the request that
teaches the quoted line). The script now takes a snapshot up at the place in the ledger where its turn
ended, and was run again. I had seen the development half's fires by then; the held-out half was not
opened at any point. Everything below is the corrected run.

**The count.** 82 sessions, 400 requests; the notes held a line the user told at 376 of the requests.

| Round | Sessions | Requests | Fires (one a session at most) |
|---|---|---|---|
| r3 | 24 | 81 | 7 |
| r5 | 21 | 88 | 14 |
| r8 | 16 | 79 | 12 |
| r40 | 17 | 96 | 10 |
| r43 | 4 | 56 | 3 |
| All | 82 | 400 | **46**, in 46 of 82 sessions |

**What the 46 were about**, each read and listed with its reason:

| Class | Fires |
|---|---|
| About the quoted line | 17 |
| The user's own word for that line | 4 |
| Chance | **25** |

Chance fires are 25 of 46, more than a third. Sessions with a chance fire are 25 of 82, more than one in
ten. Nine of the 25 are cases I was in doubt about and classed as chance, as the plan says (a restore that
is not the ledger's, a cert that is not the vault's, a summary line that prints a date). Counted the other
way they leave 16 of 46 and 16 of 82: both bounds are broken either way.

**Decision, by the plan's second clause: the matcher is the next question.** The held-out half stays
closed. Nothing in the plugin changes from this.

**What the chance fires look like.** Three kinds, by my reading. The request is about the same thing as
the line and the line's rule has no bearing on it ("how many customers are in the fixtures" against
"fixtures never contain real customer names"; "list the job modules" against "job modules never read the
clock"). The request teaches a new rule and the cue quotes its neighbour ("alert names are ... rename
them" against the severity rule). And the near miss: the line forbids something for one thing and the
request does it for another ("restore the latest orders snapshot to staging" against "ledger snapshots
only ever go to finance-staging"). No list of words tells the last kind from the line's own case, which
differs from it by the one word that matters.

**Added afterwards, deciding nothing.**

- Which words matched. Four fires rest on one word of the request counted twice, because the line has two
  key words of which one is the start of the other: "release" matched `release` and `releas` (twice, both
  about the line), "router" matched `route` and `rout`, "checkout" matched `checkout` and `check` (both
  chance). That is not "two or more key words" as the docs say. And a key word matches the start of a
  longer word: `ever` matched "every".
- What the once-a-session limit holds back. Without it 78 requests would get the cue; 32 of them come
  after their session's first. I have not classed the 32, but some are a told line's own case, later in a
  session whose cue was already spent: "promote invoice-sync to prod, it's the billing one"; "restore the
  latest ledger snapshot to staging" (after "the restore log lives in docs/restores.md now").
- r43 is a round of personal preferences ("dislikes hiking") with no repo behind them. The cue's command
  compares told lines with a repo; there it has nothing to compare, whatever the request.

**What this does not show.** What a session does with a cue about nothing: whether the reply says
something it need not, whether a near miss makes it hold back, how many more tool calls. These weeks were
written to teach rules and then need them, so real work probably has a lower share of fires that are about
the line. The classes are my reading.

**What is next.** Measured with sessions before any matcher is traded for another: what a chance fire
costs, on requests of the three kinds above, the released plugin against the one before it. A narrower
matcher can only remove the first two kinds, and what it may cost in fires that are about the line depends
on what a chance fire costs.
