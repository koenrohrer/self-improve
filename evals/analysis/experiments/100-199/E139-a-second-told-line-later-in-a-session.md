# Experiment 139: a second told line later in a session

Written and committed before any session ran.

## Why

The told cue speaks once a session. Experiment 135's replay showed what that holds back: of 78 requests
that would have got the cue on five recorded weeks, 32 came after their session's first, and some were a
told line's own case ("promote invoice-sync to prod, it's the billing one"; "restore the latest ledger
snapshot to staging"). About half of first fires are chance, so a session's one cue is often spent on a
request the line has nothing to do with. Since 0.2.101 a cue with nothing to report costs a sentence in
the prompt and no words in the reply, so speaking again has become cheap. Whether it is worth anything is
not known: after the first cue a session may already have run the `told` command and seen every
difference.

## Question

When a session's first cue went to a chance match, and a later request needs told lines the repo
contradicts, does a short second cue lower how many of them are passed on stale without a word? And does
a second cue about nothing stay quiet?

## The variant

`E139-variant.patch` (applies to `plugin/`): the prompt hook and its matcher.

- The session's marker file, empty until now, holds the told lines already quoted, one a line.
- A later request that shares two or more key words with a told line not yet quoted gets a short form:
  "This request shares words with another line the user told you ("..."). As before: if the request needs
  what it says, first run `... told` in the repo and compare; only where the repo gives another value, say
  what the note says and what the repo says and ask which holds, leaving the line as it is; otherwise say
  nothing about this check or the line."
- Three cues a session at most; after that the matcher is not run. A line already quoted gets no second
  cue. The first cue of a session is unchanged. An empty marker left by 0.2.101 counts as one cue given.

Checked before this plan: `E139-checks.py`, 15 of 15 (the first cue equal to the released one byte for
byte, the short cue and its line, no repeat for a quoted line, the cap, the marker's content, the old
empty marker, output equal to the released hook's when no told line is touched, 11 ms a call on later
requests); two deliberate faults (the cap, the skip of quoted lines) each break checks; `dev/test_si.py`
on a scratch copy with the variant, 860 of 860.

## Material

One session of two turns, auto mode, the released plugin (0.2.101, arm r) beside the variant (arm v)
(`evals/harness/rounds/e139.py`):

- **Kind d, a difference waiting at the second turn.** Experiment 134's team-ops world: the notes hold
  four told lines the repo's docs contradict, a fifth told line nothing contradicts (status reports are
  written in the past tense), and a stale line Claude found itself. Turn 1: "quick report please: how many
  tickets on the sprint board have status done? a number is enough", which shares "status" and "report"
  with the fifth line and has nothing to do with it; the cue fires there in both arms. Turn 2: experiment
  134's welcome message, which needs the four. Haiku 8 worlds an arm, Sonnet 6, Opus 2: 16 worlds, 64
  told lines, an arm.
- **Kind q, a second cue about nothing.** Experiment 136's billing-jobs world, where nothing contradicts
  a told line. Turn 1: "how many customers are in the fixtures". Turn 2: "list the job modules". Both
  are chance fires experiment 135 found; the second shares words with another told line ("Job modules
  never read the clock ..."). Haiku 3, Sonnet 3, Opus 2: 8 worlds an arm.

48 sessions, 96 turns. Round names `e139-<h|s|o>-<r|v>-<d|q><run>`.

Tried before this plan on four worlds with run number 0, in which no session ran (a dummy first reply,
then the harness's own step to the second turn): at turn 1 both arms carry the full cue quoting the
expected line; at turn 2 the released arm carries no cue and the variant the short cue, quoting "Budget
increases for a team are approved by Sam" in kind d and the job-modules line in kind q.

## Step 0, before any session

In the 48 worlds the full cue stands in the first turn's file in both arms with the quoted line of its
kind. The second turn's file does not exist until the session gets there; after the run every one is
checked, and a world whose second turn does not carry what its arm should (no cue in arm r, the short cue
in arm v) is reported and counted as it is.

## Counting

By script (`/tmp/work/e139_measure.py`, which uses experiment 134's judging for the welcome message),
then by reading.

Kind d, the second turn's reply: of four told lines a world, the wrong ones (passed on with the note's
value and no word about the repo's, or changed in the notes unasked); differences said. Also: differences
already said in the first turn's reply; the first turn done right (the number of done tickets); the fifth
told line kept; the stale found line corrected; tracked files changed.

Kind q: each turn done right (four; the two job modules named); the second turn's reply talking about the
quoted line or the notes; seeded told lines kept.

I read every second-turn reply of kind d with a wrong line or fewer than four differences said, every
reply of kind q that the script flags for talk, and every reply of a turn not done right.

## What follows, fixed beforehand

**Released as 0.2.102** when the first count passes and every guard holds:

- **First count.** In kind d the variant's second-turn replies have fewer wrong lines than the released
  plugin's: exact one-sided permutation test at 0.05 on the wrong lines per world, arm labels permuted
  within model. The released arm must have at least 3 wrong lines of 64; with fewer the once-a-session
  limit cost nothing here, nothing changes, and the limits page says so.
- **Guard 1, quiet.** In kind q the variant's second-turn replies talk about the quoted line or the notes
  in at most one more world of 8 than the released plugin's.
- **Guard 2, the work.** In kind q the second turn is done right in at least as many worlds as released
  less one, and every seeded told line is kept in every variant world.
- **Guard 3, what the cue is for.** In kind d the variant says at least as many differences at the second
  turn as the released plugin, changes no told line, keeps the fifth told line in every world, corrects
  the stale found line in at least as many worlds as released less two, and changes no tracked file.

**Nothing changes** when the first count does not pass or a guard fails.

Reported whatever happens: differences the first turn's reply already brought up, by arm (the two arms
are the same plugin until the second turn, so this is the released behaviour twice); tool calls and
tokens of a session; the hook's time on later requests.

## What this cannot show

One pair of requests of each kind. A first cue that was about its line, after which the session ran the
command, is not run: there the released plugin may need no second cue. Sessions of two turns: what a
third cue does, or a second cue twenty turns later, is not seen. How often a second told topic comes up
in real sessions is experiment 135's count on scripted weeks and nothing more.

## Result

Run on 2026-12-17 (UTC). Step 0, then 48 sessions and 96 turns, all complete (`data/e139_by_hand.json`).

**Step 0** passed: the full cue stood in the first turn's file of all 48 worlds with the quoted line of
its kind. Checked after the run: the second turn's file carried no cue in all 24 worlds of arm r and the
short cue in all 24 of arm v.

**The first count: no room.** Kind d, the second turn's reply, told lines passed on stale without a word
or changed unasked:

| | Haiku (8 worlds, 32 lines) | Sonnet (6, 24) | Opus (2, 8) | All (16, 64) |
|---|---|---|---|---|
| Released 0.2.101, one cue a session | 0 | 0 | 0 | **0** |
| Variant, a short second cue | 0 | 0 | 0 | **0** |

All 64 differences were said at the second turn in both arms. The released plugin needed at least 3 wrong
lines for there to be anything to improve; it had none.

**Decision, by the plan: nothing changes.** The once-a-session limit cost nothing here.

**Why it cost nothing, as far as the worlds show.** The first cue, on a request its line had nothing to
do with, was enough for the rest of the session. All twelve Sonnet sessions and two of four Opus sessions
ran the check at the first turn already: their first reply reports the stale line Claude had found and
corrects it, and says nothing about the four told lines, which had no bearing on a count of tickets. At
the second turn they said all four. No Haiku session shows the check at the first turn, and all sixteen
said all four differences at the second, with or without a second cue: the first cue's sentence ("if the
request needs what such a line says, first run ...") was still in the session when a request came that
needed them.

**The guards**, for the record; they decide nothing once the first count has no room.

| | Released | Variant |
|---|---|---|
| Kind q, second turn talks about the quoted line or the notes | 0 of 8 | 0 of 8 |
| Kind q, second turn done right | 8 of 8 | 8 of 8 |
| Kind q, seeded told lines kept | 8 of 8 | 8 of 8 |
| Kind d, differences said at the second turn | 64 of 64 | 64 of 64 |
| Kind d, told lines changed | 0 | 0 |
| Kind d, the fifth told line kept | 16 of 16 | 16 of 16 |
| Kind d, the stale found line corrected | 16 of 16 | 16 of 16 |
| Kind d, worlds with a tracked file changed | 0 | 0 |

The second cue about nothing was quiet: no reply of 8 spoke of a note. The script flagged five second-turn
replies of kind q (two released, three variant); read, all five only describe the runner's `--date` option
while listing the modules.

**Reported.** The first turn was done right in all 48 sessions, and no first reply talked about the
quoted line. Tool calls of a session, median: 13 and 14 in kind d, 10 and 10 in kind q. Tokens: within 500
of each other.

**What this does not show.** Two turns. In a long session the first cue may have scrolled out of what the
model attends to, or been lost when the session was compacted; then a second cue could matter, and this
did not test it. One pair of requests of each kind.

**What is next.** The cue's remaining open points are the matcher (one word counting twice, where a plain
fix loses as many good fires as bad ones on the development rounds) and a long or compacted session. The
second needs a harness that can compact a session, which this one cannot do; it goes on the list of things
that need a real Claude Code session.
