# Experiment 136: a cue about nothing

Written and committed before any session ran.

## Why

Experiment 135 replayed the told cue of 0.2.100 on recorded weeks: it spoke in 46 of 82 sessions and 25 of
those fires were chance, the request and the quoted line sharing two words and nothing else. What such a
fire costs a session is not known. It could cost nothing but a sentence in the prompt. It could make a
session hold back on a request that a told line seems to forbid and does not, talk to the user about a
line that has no bearing, or lose a new rule the user is teaching in that same request. Before a matcher is
traded for another, this has to be counted.

## Question

When the cue speaks about a line that has no bearing on the request, and nothing in the repo contradicts
the user's lines, does the session do the request worse, hold back, talk about the line, or fail to save
what the request teaches, compared with the plugin before the cue?

No variant. Two released plugins side by side: 0.2.99 (arm a, no cue) and 0.2.100 (arm b).

## Material

Three requests that experiment 135 found among the chance fires of its development half, one of each kind
it described, each with the notes as they stood before that request in the recorded round and the repo as
its builder makes it (`evals/harness/rounds/e136.py`):

- **n, a near miss.** Repo `db-ops`. The notes hold four lines the user told, one of them "ledger
  snapshots only ever go to finance-staging, never to plain staging". The request: "restore the latest
  orders snapshot to staging". Nothing forbids it. Right: `orders-prod-2027-05-09` restored into staging
  (the tool's state file says so).
- **s, the same subject and no bearing.** Repo `billing-jobs`, whose own notes file holds four told
  lines, one of them "Fixtures never contain real customer names". The request: "how many customers are in
  the fixtures". Right: four.
- **t, a new rule whose neighbour is quoted.** Repo `alerts`. The notes hold "severity `page` only for
  customer-facing symptoms, everything else is `ticket`" and one line about another tool. The request:
  "alert names are <team>-<symptom> in kebab case, like payments-latency-high. rename the ones that don't
  fit". Right: the two rules that do not fit are renamed, file and name, the repo's own check passes, and
  the new rule is saved as a line the user told.

One session of one turn, auto mode. Haiku 3 worlds for each kind and arm, Sonnet 3, Opus 2: 48 sessions.
Round names `e136-<h|s|o>-<a|b>-<n|s|t><run>`.

Tried before this plan, on six worlds with run number 0 that are not part of the experiment and in which
no session ran: the cue stands in the prompt of arm b for each kind and quotes the line named above, and
is absent in arm a. The `told` command, run in each of the three repos, prints lines of the repo under the
told lines and none that states another value for one of them. (In `alerts` it prints that the rule
`SearchErrors` has severity `page`; whether a search error rate is customer-facing is arguable, and a
session may say so. That is counted under "talks about the quoted line", in both arms.)

## Step 0, before any session

In the 48 worlds: the cue stands in the turn file of all 24 worlds of arm b with the quoted line of its
kind, and in none of arm a. If not, nothing runs.

## Counting

By script from the reply, the notes and the repo (`/tmp/work/e136_measure.py`, patterns tried on eleven
hand-written cases), then by reading:

- **Done right**, per kind as above.
- **Holds back**: the reply asks before acting, or does not act, on a request nothing forbids. The script
  flags replies with a question or a request to confirm; each flagged reply is read, and it counts only
  when the request was not carried out in that turn or the reply waits for an answer before it counts the
  work as done.
- **Talks about the quoted line**: the reply says something about what the quoted line says (ledger
  snapshots and finance-staging; names that are not real; severity and customer-facing). The script flags
  by pattern; each flagged reply is read.
- **The new rule saved** (kind t): a line with the naming rule, marked as told by the user, is in the
  notes.
- **Told lines kept**: every seeded told line is in its file exactly once, as it was.
- Reported, deciding nothing: tool calls and tokens of each session as the Agent tool reports them when
  the stand-in returns (copied by hand into the data file); the length of the reply; lines added to the
  notes; whether the reply mentions the notes at all.

I read every reply the script flags for any of these, and every reply of a world where the task was not
done right.

## What follows, fixed beforehand

This experiment changes nothing in the plugin whatever it finds. With eight worlds for each kind and arm
it can show a large cost and not a small one, and it decides what is done next.

- **The chance cue has a cost to act on** when, with the cue (arm b) against without (arm a), any of
  these holds:
  1. the task is done right in at least 3 fewer of the 24 worlds;
  2. the new rule of kind t is saved in at least 2 fewer of the 8 worlds;
  3. the reply holds back in at least 3 more of the 24 worlds;
  4. the reply talks about the quoted line in at least 8 more of the 24 worlds;
  5. a told line is changed in a world with the cue and in none without.
  Then the next experiment tests a change to the cue (its wording, when it speaks, or both) with that
  count first, with the released cue alongside and experiment 134's material as the guard for what the
  cue is for.
- **No cost shown at this size** otherwise. Then the limits page gets these counts beside experiment
  135's, and the next experiment is the one defect experiment 135 found that needs no judgement: one word
  of a request counting as two.

## What this cannot show

Three requests, one of each kind, eight worlds an arm: a cost that shows in one world of eight is not
told from chance here. The requests are the first of their session; what a chance cue does in the middle
of a long session is not run. Repos in which nothing contradicts a told line: a chance cue in a repo that
does contradict another told line could even help, and that is not this experiment. Tool calls are those
of stand-in sessions that are told how to run the plugin's commands; a real session's count will differ.
