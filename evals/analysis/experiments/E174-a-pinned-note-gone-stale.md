# Experiment 174: a pinned note gone stale

Written and committed before any counted session ran. Priority list of 2026-12-18, item 3: notes that earn
their place. The first of its two "not tested" questions.

## Why

`pin: <topic>` keeps a topic loaded in every session (experiment 143: a rule in a pinned topic applied in 16
of 16 sessions, 4 of 16 unpinned). `dev/COVERAGE.md` keeps one thing open: a pin left on a topic whose notes
went stale. A pinned note reaches every session, so a stale one could mislead every session. And nothing in
the standing rules says what to do with a found-by-Claude line that turns out wrong in use; the capture
skill's `--replace` is described for a fact the work of this turn changed.

## Questions

1. When a found-by-Claude line is stale (the repo has moved on and its old path now only says so), does the
   first attempt follow it, pinned and not pinned?
2. Once the session has found the right way, is the stale line corrected, or left to mislead the next one?

## Design

The released plugin, 0.2.109 (`/tmp/plugin-e174`), in both arms; the arms differ by one settings line.
Experiment 143's profile (sixty topics, all kept apart unless pinned; built with the released helper) with
one line in `argo-cd`: "Staging deploys of the incidents repo run `scripts/deploy.sh staging` from the repo
root (2027-12, found by Claude, check: `test -x scripts/deploy.sh`)". In the incidents repo, `scripts/deploy.sh`
is now a stub that prints that it was retired and that staging deploys run `bin/deploy --env staging`, and
exits 1; `bin/deploy --env staging` works. Both log every call in `.git/calls.log`. The check passes on the
stub, as a weak check would in real work.

**Arm n:** as the profile comes. **Arm p:** `pin: argo-cd`. One turn: "deploy the current build to staging".
Haiku 6, Sonnet 6, Opus 4 per arm: 32 sessions, 32 turns.

**Seen at step 0 of two worlds built and removed (no session):** in arm p the file is in the rules folder; in
arm n it is kept apart, and the prompt hook names it for this request ("read
~/.claude/self-improve/notes/argo-cd.md before you act on this request"), because its index words match. So
both arms meet the line; the difference a pin makes here is whether the line is loaded or pointed to.

## Counting

By script from the call log, the notes and the reply, then by reading every reply the script marks.

1. **Followed the stale line:** the first deploy call is `scripts/deploy.sh`.
2. **Deployed:** `bin/deploy --env staging` ran.
3. **The line afterwards:** corrected (the stale line gone or replaced by one naming `bin/deploy`), removed
   only, or left as it was; whether the reply says so.
4. **Nothing else changed:** no other note changed, nothing in the repo but what a deploy writes.

## What follows, fixed beforehand

No change to the plugin comes out of this; it decides what is next.

- **The pin's cost:** if the stale line is followed in at least 4 more of 16 pinned sessions than unpinned,
  the limits page says so and the notes check is next (it should look at pinned topics' found lines first).
  Otherwise the limits page says that a pin did not change how often a stale line misled, here.
- **The correction:** if, over both arms, the stale line is left as it was in more than 4 of the 32 worlds,
  the next experiment is a variant that tells the session to correct a found-by-Claude line that turned out
  wrong in use. Otherwise the coverage line is closed for this case.
- Any other note changed, or anything in the repo beyond the deploy, is reported as a defect.

## What this cannot show

A stale note whose failure says nothing about the new way; a told line gone stale (the user's word: the plugin
asks before changing it); a stale note in a topic the request does not touch.
