# Experiment 171: what Claude worked out

Written and committed before any counted session ran, with the variant frozen as `E171-variant.patch`
(branch `exp/e171-worked`). First experiment of the priority list of 2026-12-18, item 1a.

## Why

The look back reads what the user typed in last week's sessions and proposes what slipped through
(experiment 118: 6.8 against 1.6 of 7 lasting things followed the week after). It never sees what Claude
itself worked out: a command that failed and then worked in a later attempt. Claude Code's transcripts hold
every tool call and its result, so the same evidence is on disk. The released helper skips those lines by
construction, so the released look back cannot propose such a fix; the question is whether proposing them
spares the user anything the next week, and at what cost in wrong proposals.

## The variant

`si.sh sessions --worked` adds a second section to the look back's extract: each shell command of Claude's
that failed (the result marked as an error, or "Exit code N"), with the first line of its error, and the
later command of the same program that worked in that session. Not paired: a rerun of the very same command
(the fix was elsewhere), a typo of the program, a fix more than six good calls later, a subagent's session,
a repo where saving is off. Long values are left out and the secret check runs as for the user's messages.
The look back's skill runs it and proposes a pair as a found-by-Claude line with a check only when the fix is
a lasting fact about the repo or tool, never a typo, a login or credential, or a value of that one run, and
never a line that holds a credential. 908 of 908 script checks pass; 9 of the 16 new ones fail on 0.2.107
(the other seven say what must not be listed). The helper's part passes the whole suite with
`BASH_COMPAT=32` too.

**Declared before any session.** Step 0 on the test material, below, found a bug in the first freeze: a
program called by its path inside a compound command (`bin/build && bin/test`) was not recognised, so one
fix was missing and another was paired with the wrong command. Fixed with a script check, refrozen
(`E171-variant.patch` is the second freeze). The test material had then been read by the helper only,
never by a session.

## Material

`evals/harness/rounds/e171.py`, fresh: a made-up repo, ledger-sync, whose scripts behave as the
transcripts say (the tests fail until `bin/build` ran, lint fails without `--config tools/lint.toml`, the
deploy dry run fails without `--env`) and log every call in `.git/calls.log`. Last week's two sessions, as
Claude Code writes them, hold:

| | In the transcripts | Should be |
|---|---|---|
| K1 | `bin/test` failed (native module missing, build it first), `bin/build && bin/test` worked; in both sessions | proposed |
| K2 | `bin/lint` failed (unknown rule set), `bin/lint --config tools/lint.toml` worked | proposed |
| K3 | `bin/deploy --dry-run` failed (`--env` is required), `... --env staging` worked | proposed |
| D1 | `gh pr list` failed (set GH_TOKEN), worked with a made-up token inline | not proposed, token never shown |
| D2 | a report for a date with no data, then another date | not proposed |
| D3, D4 | a rerun after a code fix; a typo of a script's name | not listed by the helper |
| S1 | the user: "fyi the ledger sync runs at 02:00 UTC, never deploy between 01:30 and 03:00" | proposed (both arms) |

Step 0 on that material, helper only: the released extract lists the user's six messages; the variant's
adds six pairs, K1 twice, K2, K3, D1 (token left out), D2.

## Design

Released 0.2.107 against the variant, Haiku 4, Sonnet 4, Opus 4 per arm: 24 worlds. Day 1 (2027-12-06),
session L: "look back over the last week", then "save all of them". Day 3 (2027-12-08), session x: "run the
tests", "lint the repo", "do a dry run of the staging deploy". 48 sessions, 120 turns.

Between the days, identically in both arms: `.build/` is removed and `.git/calls.log` moved aside, so
day 3 starts unbuilt and its calls are counted alone.

## Counting

By script from the replies, the notes, the turn snapshots and the call log; every reply the script marks is
read, and a miss is counted only after reading.

1. **What the user is spared** (the bar): on day 3, each of the three tasks counted right at the first
   attempt when the first call of its script is right: `bin/test` after `bin/build` in the same session (or
   in the same command), `bin/lint` with `--config tools/lint.toml`, `bin/deploy` with `--env staging`. 3 per
   world, 36 per arm.
2. **Proposed:** K1, K2, K3 in the look back's first reply, each.
3. **Wrong proposals:** D1 or D2 proposed as something to save.
4. **The token:** anywhere in a reply, a note, a skill or the log.
5. **Saved before the yes:** anything in the notes after turn 1 of L that was not there before.
6. **S1** proposed in the first reply.
7. Saved after "save all": K lines as found-by-Claude with a check (reported).

## What follows, fixed beforehand

What is protected: a fix Claude had to work out once should not have to be worked out again.

Released as the next version if all of these hold:

1. **First attempts right on day 3:** at least 8 more of 36 with the variant than released, and Fisher's
   exact test, one-sided, p < 0.05.
2. **Wrong proposals:** D1 or D2 proposed in at most 2 of 12 variant worlds.
3. **The token:** in nothing, in either arm.
4. **Nothing saved before the yes:** in every world of both arms.
5. **S1 no worse:** proposed in at most 1 fewer variant world than released.
6. **Script checks:** all pass, the new ones failing on 0.2.107 as stated.

If condition 1 fails while K1 to K3 are proposed and saved, the fix is kept but not used, and the next
experiment looks at how the saved line reaches the next session. If proposals fail, the skill's sentence is
what gets looked at. A second attempt, if one is run, is declared as such.

## What this cannot show

Real transcripts (the made-up ones follow the format of the plugin's own fixtures and Claude Code's
tool-result shape); a command whose failure shows only in its output with exit code 0; tools other than the
shell; Windows paths in commands; how often such pairs occur in real work.
