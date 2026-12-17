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
