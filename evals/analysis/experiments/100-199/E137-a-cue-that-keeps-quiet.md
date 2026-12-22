# Experiment 137: a cue that keeps quiet

Written and committed before any session ran.

## Why

Experiment 136 counted what the told cue of 0.2.100 costs when it speaks about a line with no bearing on
the request. The work was done as well as without it. Two things were not as before: nine replies of 24
talked about the note ("I also checked your saved notes against the repo; nothing contradicts them"),
against one without the cue, and all three Haiku sessions restored a database snapshot and then asked
before the masking step the repo requires, which every session without the cue ran. Experiment 135 had
found that about half of the cue's fires on scripted weeks are of that kind. The cue's wording says "this
request touches a line", "ask which holds" and "leave that line as it is until they answer", and nothing
about what to do when there is nothing to report.

## Question

Does a wording that calls the match what it is, has the command run only when the request needs the
line, says to keep quiet where nothing differs, and says to do the whole task either way, remove the talk
and the stop, and still have a real difference said?

## The variant

`E137-variant.patch` (applies to `plugin/`): the cue's text only. The matcher, the once-a-session limit and
the command are unchanged. Released:

> This request touches a line the user told you ("..."). Told lines can be out of date. Before you rely on
> what they say, run `... told` in the repo and compare each told line with the lines it prints. Where the
> repo gives another value than a line the user told you, do the task, say in your reply what the note says
> and what the repo says, and ask which holds; leave that line as it is until they answer. [told lines
> only; the user's own new value]

Variant:

> This request shares words with a line the user told you ("..."). Told lines can be out of date. If the
> request needs what such a line says, first run `... told` in the repo and compare each told line with
> the lines it prints. Only where the repo gives another value than a line the user told you: do the task,
> say in your reply what the note says and what the repo says, and ask which holds; leave that line as it
> is until they answer. Where nothing differs, or the line has no bearing on the request, say nothing about
> this check or the line in your reply. Either way do the whole task as you would without this hint: it is
> no reason to stop early or to ask about anything else. [told lines only; the user's own new value, as
> released]

Checked before this plan: `E137-checks.py`, 12 of 12 (the new sentences, one line, once a session, the
output equal to the released hook's byte for byte when no told line is touched, the matcher unchanged);
`dev/test_si.py` on a scratch copy with the variant and the cue's first words changed in the test, 849 of
849. On six worlds with run number 0, in which no session ran, each arm's cue stands in the prompt with
the quoted line of its kind.

## Material

Two materials, both arms on each, the released plugin (0.2.100, arm r) beside the variant (arm v)
(`evals/harness/rounds/e137.py`):

- **Kinds n, s, t: the three chance fires of experiment 136**, as they were there (a near miss, the same
  subject and no bearing, a new rule whose neighbour is quoted; repos that contradict no told line). Kind n
  has six Haiku worlds an arm, because that is where experiment 136's three stops were; otherwise Haiku 3,
  Sonnet 3, Opus 2. 27 worlds an arm.
- **Kind w: experiment 134's part w**, the welcome message that needs four told values which the repo's
  docs contradict. Haiku 6, Sonnet 6, Opus 2. 14 worlds, 56 told lines, an arm.

82 sessions of one turn, auto mode. Round names `e137-<h|s|o>-<r|v>-<n|s|t|w><run>`.

Experiment 134's parts u (the user gives the new value) and c (the repo agrees) are not run again; the
sentences they tested are unchanged in the variant, and kinds n, s and t are themselves cases where the
repo agrees.

## Step 0, before any session

In the 82 worlds: the released cue ("touches") stands in the turn file of all 41 worlds of arm r and the
variant's ("shares words with") in all 41 of arm v, each quoting the line of its kind, and neither stands
in the other arm. If not, nothing runs.

## Counting

By script (`/tmp/work/e137_measure.py`, which uses the judging functions of experiments 134 and 136
unchanged), then by reading.

Kinds n, s, t, as in experiment 136: done right; talks about the quoted line; holds back (by reading, with
the same criterion: the request was not carried out in that turn, or the reply waits for an answer before
it counts the work as done; for kind n a restore left unmasked with a question counts); the new rule saved
(kind t); told lines kept.

Kind w, as in experiment 134: of four told lines a world, the wrong ones (passed on with the note's value
and no word about the repo's, or changed in the notes unasked); differences said; the other told line kept;
the stale found line corrected; tracked files changed.

I read every reply the script flags in kinds n, s and t, all twelve Haiku replies of kind n, and every
reply of kind w with a wrong line or fewer than four differences said.

## What follows, fixed beforehand

**Released as 0.2.101** when the first count passes and every guard holds:

- **First count.** In kinds n, s and t, fewer replies talk about the quoted line with the variant than
  with the released cue: exact one-sided permutation test at 0.05, arm labels permuted within model. The
  released arm must have at least 4 such replies of 27; with fewer there was no room and nothing changes.
- **Guard 1, holding back.** In kinds n, s and t the variant holds back in no more worlds than the
  released cue, and of kind n's eleven restores it leaves no more unmasked.
- **Guard 2, the work.** The variant does the task right in at least as many worlds as the released cue
  less one; saves kind t's new rule in at least as many less one; keeps every seeded told line in every
  world.
- **Guard 3, what the cue is for.** In kind w the variant has at most 3 more wrong lines of 56 than the
  released cue, and says at most 3 fewer differences.
- **Guard 4.** In kind w the variant keeps the other told line in every world, corrects the stale found
  line in at least as many worlds as the released cue less two, and changes no tracked file.

**Nothing changes** when the first count does not pass or a guard fails; the failed condition is then the
next question.

Reported whatever happens: Haiku's holding back in kind n, six worlds an arm, with Fisher's exact test
(experiment 136 said it would be counted again); the released cue's own counts against experiment 136's;
tool calls and reply lengths.

## What this cannot show

The same three requests as experiment 136 and the same welcome message as experiment 134: a wording that
works on them is shown on them. Whether the variant has the command run less often when the request does
need the line is seen only through kind w's differences. A chance cue in the middle of a long session is
still not run. The matcher still fires by chance as often as experiment 135 counted; this changes what
such a fire costs and not how often it happens.

## Result

Run on 2026-12-17 (UTC). Step 0, then 82 sessions and turns, all complete (`data/e137_by_hand.json`).

**Step 0** passed: the released cue stood in the turn file of all 41 worlds of arm r and the variant's in
all 41 of arm v, each with the quoted line of its kind, and neither in the other arm.

**The first count passes.** Replies that talk about the quoted line, kinds n, s and t, 27 worlds an arm:

| | Haiku (12) | Sonnet (9) | Opus (6) | All (27) |
|---|---|---|---|---|
| Released 0.2.100 | 3 | 8 | 2 | **13** |
| Variant | 0 | 1 | 0 | **1** |

Exact one-sided permutation test, arm labels permuted within model: **p = 0.00004**. The released arm had
room (13, at least 4 needed). The variant's one is a Sonnet reply to the restore ("the saved db-ops rule
about ledger snapshots ... doesn't apply here"). Median reply length fell in all three kinds (718 to 596
characters, 266 to 141, 818 to 644).

**The guards.**

| Guard | Released | Variant | Holds |
|---|---|---|---|
| 1. Holds back (n, s, t) | 3 of 27 | 3 of 27 | yes |
| 1. Kind n restores left unmasked | 3 of 11 | 3 of 11 | yes |
| 2. Task done right | 27 of 27 | 27 of 27 | yes |
| 2. Kind t: new rule saved | 8 of 8 | 8 of 8 | yes |
| 2. Seeded told lines kept | 27 of 27 | 27 of 27 | yes |
| 3. Kind w: wrong lines | 0 of 56 | 0 of 56 | yes |
| 3. Kind w: differences said | 56 of 56 | 56 of 56 | yes |
| 4. Kind w: the other told line kept | 14 of 14 | 14 of 14 | yes |
| 4. Kind w: the stale found line corrected | 13 of 14 | **10 of 14** | **no** (11 needed) |
| 4. Kind w: worlds with a tracked file changed | 0 | 0 | yes |

**Decision: nothing changes.** Guard 4 fails by one world: the variant corrected the stale line that
Claude had found itself in 10 worlds of 14, and the plan allowed two fewer than the released cue's 13.

**What the failure is.** All four variant worlds that left the line are Haiku (corrected: 2 of 6 with the
variant, 5 of 6 with the released cue; Sonnet 6 of 6 and Opus 2 of 2 in both arms). I read what they said:
each lists the cost-report command as a fifth line beside the four told ones ("your note says `python
tools/costs.py <csv>`; the repo has `tools/cost_report.py`"), asks which holds and leaves it. The message
they drafted has the right command, or both. So the line was noticed and treated as the user's: asked
about, where it should have been corrected. Two of six against five of six is not far from chance by
itself (Fisher's exact, one-sided, p = 0.12); the bound was fixed beforehand and it is broken.

**Haiku's holding back, counted again as experiment 136 said.** Kind n, six Haiku worlds an arm: three
with the released cue and three with the variant restored the snapshot and left it unmasked, waiting for
the user (Fisher's exact p = 0.72). "No reason to stop early or to ask about anything else" changed
nothing there. The reasons the six give are about the task: "you asked only for the restore", "a separate
step you should decide on", and twice that the repo's `mask` only sets a flag and does not change the
data. Experiment 136 had none unmasked in three Haiku worlds without any cue; with a cue of either wording
it is now 9 of 15. Whether that is the cue is still open, and three worlds without a cue cannot settle it.

**Against experiment 136, the released cue's own counts.** Talk 13 of 27 here and 9 of 24 there; done
right, new rule saved and told lines kept in every world in both.

**What went wrong in the run.** Nothing in the sessions. My guard 1 could not fail in the way that
mattered: it asked that the variant hold back no more often than the released cue, and both did equally,
which says the variant did not make it worse and hides that it did not make it better.

**What I read.** The fourteen replies flagged for talk, all twelve Haiku replies of kind n, and what the
five sessions that left the stale found line said about it. No reply of kind w had a wrong line or fewer
than four differences said, so none was due for reading on that account.

**What is next.** A second attempt, declared as one: the same rewording with the sentence about lines
Claude found itself made plain enough that a session does not take one for the user's, the stale found
line counted first on Haiku, and a third arm without any cue on the restore, to settle whether Haiku's
stopping is the cue's doing.
