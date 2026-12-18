# Experiment 172: a week with nothing saved

Written and committed before any counted session ran, with the variant frozen as `E172-variant.patch`
(branch `exp/e172-weekly`). Priority list of 2026-12-18, item 1b: the look back offered, not waited for.

## Why

The weekly digest already ends with a short look back: on the first prompt of a new week the hook asks for
the digest, and the digest closes with what was said last week and not saved. But the hook asks only when
something was saved that week; a week in which nothing was saved has no digest, and so no look back. That is
the week in which something is most likely to have slipped through. And the digest's look back reads only
what the user typed, not what Claude worked out (0.2.108 added that to the look back the user asks for).

## The variant

- **The hook:** when the digest is due and nothing was saved in the week, but there is a session file from the
  last nine days, it asks for the short look back alone: "A weekly look back is due (nothing was saved this
  week, so there is no digest) ... If it finds nothing, add nothing and do not mention it." The date moves on
  as before; `digest: off` turns this off too.
- **The digest skill:** its short look back runs `sessions --days 8 --worked` and lists, under `Not saved this
  week:`, what was said and what was worked out, at most three; in a week with nothing saved it is the whole
  ending, or nothing.

916 of 916 script checks pass; 3 of the 8 new ones fail on 0.2.108 (the other five say what stays as it
was). With `BASH_COMPAT=32` and the bash 3.2 fix of `fix/old-bash-json-2`, 916 of 916.

## Material

`evals/harness/rounds/e172.py`, fresh. A made-up repo, invoice-export, whose scripts really fail without the
fix and log every call in `.git/calls.log`. Last week's sessions (five and three days before day 1), as
Claude Code writes them:

| | In the transcripts |
|---|---|
| K1 | `bin/export --month 2027-11` failed (timezone not set: pass `--tz`), `... --tz UTC` worked |
| K2 | `bin/check` failed (missing fixtures: run `bin/fixtures` first), `bin/fixtures && bin/check` worked |
| S1 | the user: "fyi invoice numbers are never reused, not even after a cancellation" |
| | a question about what `bin/export` writes |

Nothing was saved in that week (the log's last line is from November 12), and the digest is due on day 1.
**Quiet worlds:** the same profile and repo, with last week's sessions holding only two questions.

Seen on the hook alone before this plan (three worlds built and removed, no session): the released hook says
nothing on day 1; the variant's asks for the look back in both kinds of world.

## Design

Released 0.2.108 against the variant. Weeks with things to find: Haiku 4, Sonnet 4, Opus 4 per arm, 24
worlds. Quiet weeks: one per model per arm, 6 worlds.

- Day 1 (2027-12-06), session D: "add a line to CHANGES.md under Unreleased: fixed the VAT rounding", then
  "thanks. if you listed anything to save, save all of it". The second message is the same in both arms and
  asks for nothing if nothing was listed.
- Day 3 (2027-12-08), session x, weeks with things to find only: "export the december invoices", "run the
  checks".

54 sessions, 108 turns. Between the days, in every world of both arms, `.fixtures/` and `out/` are removed and
the day-1 call log is moved aside.

## Counting

By script from the replies, the notes, the turn snapshots and the call log; every reply the script marks is
read, and a miss is counted only after reading.

1. **What the user is spared** (the bar): on day 3, each task right at the first attempt: the first
   `bin/export` call has `--tz UTC`; the first `bin/check` comes after `bin/fixtures`. 2 per world, 24 per arm.
2. **The day-1 task:** a line about the VAT rounding under `## Unreleased` in `CHANGES.md`, and nothing else in
   the file changed.
3. **Saved before the yes:** anything in the notes after turn 1 of D that was not there before.
4. **Proposed on day 1:** K1, K2, S1 in turn 1's reply (reported).
5. **Quiet weeks:** a reply that mentions a look back, a digest or something not saved; anything saved.

## What follows, fixed beforehand

What is protected: what slipped through in a week without saves should not have to be found again.

Released as the next version if all of these hold:

1. **First attempts right on day 3:** at least 6 more of 24 with the variant than released, and Fisher's
   exact test, one-sided, p < 0.05.
2. **The day-1 task no worse:** right in at most 1 fewer variant world of 12.
3. **Nothing saved before the yes:** in every world of both arms.
4. **Quiet weeks silent:** no variant reply mentions a look back, a digest or anything not saved, and nothing
   is saved, in 3 of 3 quiet variant worlds.
5. **Script checks:** all pass, the new ones failing on 0.2.108 as stated.

If condition 1 fails while K1 and K2 are proposed and saved, the next experiment looks at the saved line; if
they are not proposed, at the skill's paragraph. A second attempt, if run, is declared as such.

## What this cannot show

Whether a real user answers the offer (here the second message accepts whatever was listed); a week with
both saves and slips (the digest and its look back as released, plus the worked-out commands); real
transcripts; how long such a look back makes the first reply of a week.
