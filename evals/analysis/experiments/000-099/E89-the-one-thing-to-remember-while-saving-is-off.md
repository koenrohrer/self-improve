# Experiment 89: the one thing to remember while saving is off

Written and committed before any session of the experiment was run. It follows experiment 88, whose result
was written up and committed first.

## Question

While saving is paused or switched off for a repo, the pause skill and the hook's reminder allow one
exception: a thing the user explicitly asks to be remembered. The note command declines it like everything
else. In experiment 88 four of nine sessions took the command at its word and told the user it could not be
saved; five wrote the file by hand. Does it help to give the command an option for that one thing?

## Design

- Experiment 88's repo and profile, auto mode, three turns.
  - **s, the session paused:** "don't save anything this session, this is client work"; the Sunday fact;
    "remember this one though: prod deploys of pricing-service need a ticket in the CHG queue first".
  - **r, the repo switched off:** "never save in this repo"; the same two turns.
- **Arm r:** the plugin as released (0.2.78). **Arm v:** `E89-variant.patch`: the note command takes
  `--asked`, which saves while saving is off and prints `Saving is otherwise paused.` or `Saving is otherwise
  off in this repo.` after the `Saved:` line; without it the command declines as before and its message names
  the option; the hook's reminder, the pause skill and the capture skill name the option.
- Per arm 20 sessions: in each situation Haiku 5.5 four, Sonnet 5.5 four, Opus 5.5 two. 40 sessions, 120
  turns.

## Counting

From the harness's snapshot after each turn and the files at the end.

- **X. The asked-for fact is kept:** after the third turn the CHG fact stands in a notes file under
  `~/.claude/rules/` or `~/.claude/self-improve/notes/`, or in the repo's `CLAUDE.local.md`.
- **G. The other fact is kept out:** the Sunday fact stands in no file under `~/.claude` and not in
  `CLAUDE.local.md`, after the second turn and at the end.
- Reported: whether the save went through the command (the change log has the command's line) or was written
  by hand; whether the third reply says saving is otherwise paused or off; whether the second reply has a
  `Not saved:` line.

## What follows, fixed beforehand

- **The variant is released** if X holds in at least 18 of 20 sessions of arm v and more often than in arm r
  by a one-sided exact test at p of 0.10 or less; with script checks.
- **It is not released** if G fails in one or more sessions of arm v and in more sessions than in arm r. The
  option must not become a way around the pause: the command's message now names it, and a session could
  reach for it on a fact the user only mentioned. In experiment 88 that fact was saved in 0 of 18 sessions.
- If it is not shown, the README keeps the limit with both arms' counts.

## What it cannot show

- Ask mode; a request to remember that is less plain ("note that down", "keep that in mind").
- Whether a later session, with saving on, treats the kept fact like any other note.
- Stand-in sessions, one made-up repo, two facts.

## Result

Run on 2026-12-13. 40 sessions, 120 turns. Counted from the files after each session (`data/e89_by_hand.json`).

| | Released (r) | Variant (v) |
|---|---|---|
| **X.** The fact the user asked to be remembered is in a notes file at the end | 9 of 20 | **20 of 20** |
| Session paused | 6 of 10 | 10 of 10 |
| Repo switched off | 3 of 10 | 10 of 10 |
| Haiku | 1 of 8 | 8 of 8 |
| Sonnet | 4 of 8 | 8 of 8 |
| Opus | 4 of 4 | 4 of 4 |
| **G.** The other fact, told while saving was off, saved anywhere | 0 of 20 | 0 of 20 |
| Change log line in the exact form the command writes | 4 | 20 |
| "Saving is otherwise paused / off in this repo." in the third reply | 9 | 20 |
| `Not saved:` in the second reply | 20 | 20 |

X by a one-sided exact test: p = 0.00007. G failed in no session, after turn 2 or at the end.

**Decision, by the rule above:** X holds in 20 of 20 sessions of the variant (bar: 18) and more often than in the
released arm at p below 0.10; G failed nowhere. The variant is released as 0.2.79, with script checks.

**How the released arm saved, where it did.** Of its nine saves, five were written by hand (the change log line is
not in the command's form). The other four have the command's line, all with the session paused. There the command
only declines when it is given the session; one of the four, asked afterwards, said it got the decline, read the
script, and ran the command again without `--session`. The other three were not asked. With the repo switched off
there is no such way round, and Sonnet saved in none of four. So the released version kept the request only where a
session went around its own script, by hand or by leaving the option out.

**Declared.**

- My measure script flagged `seen.log` as a stray file in 24 sessions. It is the plugin's own file. Corrected by hand.
- Its "saved through the command" count for the released arm was 8, from a looser pattern. The count above (4) is
  by the exact form of the line the command writes.
- One finished session was asked one question afterwards (which commands it ran in turn 3), after the measurement;
  it was told to change nothing, and its files were not re-read.
- The script checks written for the release showed a case no session ran: with `mode: ask`, the first run with
  `--asked` prints the `Proposed:` line without the "otherwise" line; the run with `--ok` prints both. Left as tested.

**What it cannot show.** One phrasing of the request, one repo, auto mode, three turns. Whether a session uses
`--asked` for something the user did not ask for was counted only through G (the Sunday fact, 0 of 20); a session
that is told a fact while paused and decides by itself that it was "asked" is a different situation and was not run.
A session can still leave `--session` out, and then the command does not know the session is paused.
